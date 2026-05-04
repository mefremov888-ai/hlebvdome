"""Product Service — categories + products CRUD, public catalog queries."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Product, ProductCategory


class ProductService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Categories ─────────────────────────────────────────────────────
    async def list_categories(self) -> list[ProductCategory]:
        stmt = (
            select(ProductCategory)
            .where(ProductCategory.is_deleted.is_(False))
            .order_by(ProductCategory.sort_order, ProductCategory.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_category_by_id(self, category_id: UUID) -> Optional[ProductCategory]:
        stmt = select(ProductCategory).where(
            ProductCategory.id == category_id,
            ProductCategory.is_deleted.is_(False),
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_category_by_slug(self, slug: str) -> Optional[ProductCategory]:
        stmt = select(ProductCategory).where(
            ProductCategory.slug == slug,
            ProductCategory.is_deleted.is_(False),
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_category(self, data: dict) -> ProductCategory:
        category = ProductCategory(**data)
        self.db.add(category)
        await self.db.flush()
        return category

    async def update_category(
        self, category_id: UUID, data: dict
    ) -> Optional[ProductCategory]:
        category = await self.get_category_by_id(category_id)
        if not category:
            return None
        for key, value in data.items():
            setattr(category, key, value)
        await self.db.flush()
        # Refresh server-side onupdate fields (updated_at) to avoid lazy-load in async context
        await self.db.refresh(category)
        return category

    async def delete_category(self, category_id: UUID) -> bool:
        category = await self.get_category_by_id(category_id)
        if not category:
            return False
        category.is_deleted = True
        category.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True

    # ── Products ───────────────────────────────────────────────────────
    async def list_products(
        self,
        *,
        category_slug: Optional[str] = None,
        category_id: Optional[UUID] = None,
        featured: Optional[bool] = None,
        in_stock: Optional[bool] = None,
        is_new: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Product], int]:
        base = select(Product).where(Product.is_deleted.is_(False))

        if category_slug:
            cat = await self.get_category_by_slug(category_slug)
            if cat is None:
                return [], 0
            base = base.where(Product.category_id == cat.id)
        elif category_id:
            base = base.where(Product.category_id == category_id)

        if featured is not None:
            base = base.where(Product.is_featured.is_(featured))
        if in_stock is not None:
            base = base.where(Product.in_stock.is_(in_stock))
        if is_new is not None:
            base = base.where(Product.is_new.is_(is_new))

        total = (
            await self.db.execute(
                select(func.count()).select_from(base.subquery())
            )
        ).scalar_one()

        stmt = (
            base.order_by(Product.sort_order, Product.name)
            .limit(limit)
            .offset(offset)
        )
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, int(total or 0)

    async def get_product_by_id(self, product_id: UUID) -> Optional[Product]:
        stmt = select(Product).where(
            Product.id == product_id,
            Product.is_deleted.is_(False),
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_product_by_slug(self, slug: str) -> Optional[Product]:
        stmt = select(Product).where(
            Product.slug == slug,
            Product.is_deleted.is_(False),
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_product(self, data: dict) -> Product:
        if data.get("category_id") is not None:
            if not await self.get_category_by_id(data["category_id"]):
                raise ValueError("category_id does not refer to an existing category")
        product = Product(**data)
        self.db.add(product)
        await self.db.flush()
        return product

    async def update_product(
        self, product_id: UUID, data: dict
    ) -> Optional[Product]:
        product = await self.get_product_by_id(product_id)
        if not product:
            return None
        if "category_id" in data and data["category_id"] is not None:
            if not await self.get_category_by_id(data["category_id"]):
                raise ValueError("category_id does not refer to an existing category")
        for key, value in data.items():
            setattr(product, key, value)
        await self.db.flush()
        # Refresh server-side onupdate fields (updated_at) to avoid lazy-load in async context
        await self.db.refresh(product)
        return product

    async def delete_product(self, product_id: UUID) -> bool:
        product = await self.get_product_by_id(product_id)
        if not product:
            return False
        product.is_deleted = True
        product.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True
