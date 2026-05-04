"""Content Service — Recipes, Blog articles, Seasonal pages, FAQ."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional, TypeVar
from uuid import UUID

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.content_models import BlogArticle, FaqItem, Recipe, SeasonalPage
from app.services.audit_service import AuditService

T = TypeVar("T")


class ContentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Recipes ────────────────────────────────────────────────────────
    async def list_recipes(
        self,
        *,
        status: Optional[str] = "published",
        difficulty: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 24,
        offset: int = 0,
    ) -> tuple[list[Recipe], int]:
        base = select(Recipe).where(Recipe.is_deleted.is_(False))
        if status:
            base = base.where(Recipe.status == status)
        if difficulty:
            base = base.where(Recipe.difficulty == difficulty)
        if search:
            like = f"%{search.lower()}%"
            base = base.where(
                or_(
                    func.lower(Recipe.title).like(like),
                    func.lower(func.coalesce(Recipe.description, "")).like(like),
                )
            )

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(Recipe.published_at), desc(Recipe.created_at))
                    .limit(limit)
                    .offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def get_recipe_by_slug(self, slug: str, *, only_published: bool = True) -> Optional[Recipe]:
        stmt = select(Recipe).where(Recipe.slug == slug, Recipe.is_deleted.is_(False))
        if only_published:
            stmt = stmt.where(Recipe.status == "published")
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_recipe(self, recipe_id: UUID) -> Optional[Recipe]:
        stmt = select(Recipe).where(Recipe.id == recipe_id, Recipe.is_deleted.is_(False))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_recipe(self, data: dict, *, actor: str = "admin") -> Recipe:
        recipe = Recipe(**data)
        if recipe.status == "published" and recipe.published_at is None:
            recipe.published_at = datetime.now(timezone.utc)
        self.db.add(recipe)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="recipe.created", entity_type="recipe", entity_id=recipe.id
        )
        return recipe

    async def update_recipe(self, recipe_id: UUID, data: dict, *, actor: str) -> Optional[Recipe]:
        recipe = await self.get_recipe(recipe_id)
        if not recipe:
            return None
        for k, v in data.items():
            setattr(recipe, k, v)
        if recipe.status == "published" and recipe.published_at is None:
            recipe.published_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="recipe.updated", entity_type="recipe", entity_id=recipe.id
        )
        return recipe

    async def delete_recipe(self, recipe_id: UUID, *, actor: str) -> bool:
        recipe = await self.get_recipe(recipe_id)
        if not recipe:
            return False
        recipe.is_deleted = True
        recipe.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="recipe.deleted", entity_type="recipe", entity_id=recipe.id
        )
        return True

    # ── Blog ───────────────────────────────────────────────────────────
    async def list_articles(
        self,
        *,
        status: Optional[str] = "published",
        category: Optional[str] = None,
        tag: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 24,
        offset: int = 0,
    ) -> tuple[list[BlogArticle], int]:
        base = select(BlogArticle).where(BlogArticle.is_deleted.is_(False))
        if status:
            base = base.where(BlogArticle.status == status)
        if category:
            base = base.where(BlogArticle.category == category)
        if tag:
            base = base.where(BlogArticle.tags.contains([tag]))
        if search:
            like = f"%{search.lower()}%"
            base = base.where(
                or_(
                    func.lower(BlogArticle.title).like(like),
                    func.lower(func.coalesce(BlogArticle.excerpt, "")).like(like),
                )
            )

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(BlogArticle.published_at), desc(BlogArticle.created_at))
                    .limit(limit)
                    .offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def get_article_by_slug(
        self, slug: str, *, only_published: bool = True
    ) -> Optional[BlogArticle]:
        stmt = select(BlogArticle).where(
            BlogArticle.slug == slug, BlogArticle.is_deleted.is_(False)
        )
        if only_published:
            stmt = stmt.where(BlogArticle.status == "published")
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_article(self, article_id: UUID) -> Optional[BlogArticle]:
        stmt = select(BlogArticle).where(
            BlogArticle.id == article_id, BlogArticle.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_article(self, data: dict, *, actor: str = "admin") -> BlogArticle:
        article = BlogArticle(**data)
        if article.status == "published" and article.published_at is None:
            article.published_at = datetime.now(timezone.utc)
        self.db.add(article)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="article.created", entity_type="blog_article", entity_id=article.id
        )
        return article

    async def update_article(
        self, article_id: UUID, data: dict, *, actor: str
    ) -> Optional[BlogArticle]:
        article = await self.get_article(article_id)
        if not article:
            return None
        for k, v in data.items():
            setattr(article, k, v)
        if article.status == "published" and article.published_at is None:
            article.published_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="article.updated", entity_type="blog_article", entity_id=article.id
        )
        return article

    async def delete_article(self, article_id: UUID, *, actor: str) -> bool:
        article = await self.get_article(article_id)
        if not article:
            return False
        article.is_deleted = True
        article.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="article.deleted", entity_type="blog_article", entity_id=article.id
        )
        return True

    # ── Seasonal ───────────────────────────────────────────────────────
    async def list_seasonal(
        self, *, only_active: bool = False, status: Optional[str] = None
    ) -> list[SeasonalPage]:
        stmt = select(SeasonalPage).where(SeasonalPage.is_deleted.is_(False))
        if status:
            stmt = stmt.where(SeasonalPage.status == status)
        if only_active:
            now = datetime.now(timezone.utc)
            stmt = stmt.where(
                SeasonalPage.status == "published",
                or_(SeasonalPage.active_from.is_(None), SeasonalPage.active_from <= now),
                or_(SeasonalPage.active_until.is_(None), SeasonalPage.active_until >= now),
            )
        return list((await self.db.execute(stmt.order_by(SeasonalPage.title))).scalars().all())

    async def get_seasonal_by_slug(
        self, slug: str, *, only_published: bool = True
    ) -> Optional[SeasonalPage]:
        stmt = select(SeasonalPage).where(
            SeasonalPage.slug == slug, SeasonalPage.is_deleted.is_(False)
        )
        if only_published:
            stmt = stmt.where(SeasonalPage.status == "published")
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_seasonal(self, seasonal_id: UUID) -> Optional[SeasonalPage]:
        stmt = select(SeasonalPage).where(
            SeasonalPage.id == seasonal_id, SeasonalPage.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_seasonal(self, data: dict, *, actor: str = "admin") -> SeasonalPage:
        page = SeasonalPage(**data)
        if page.status == "published" and page.published_at is None:
            page.published_at = datetime.now(timezone.utc)
        self.db.add(page)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="seasonal.created", entity_type="seasonal_page", entity_id=page.id
        )
        return page

    async def update_seasonal(
        self, seasonal_id: UUID, data: dict, *, actor: str
    ) -> Optional[SeasonalPage]:
        page = await self.get_seasonal(seasonal_id)
        if not page:
            return None
        for k, v in data.items():
            setattr(page, k, v)
        if page.status == "published" and page.published_at is None:
            page.published_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="seasonal.updated", entity_type="seasonal_page", entity_id=page.id
        )
        return page

    async def delete_seasonal(self, seasonal_id: UUID, *, actor: str) -> bool:
        page = await self.get_seasonal(seasonal_id)
        if not page:
            return False
        page.is_deleted = True
        page.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="seasonal.deleted", entity_type="seasonal_page", entity_id=page.id
        )
        return True

    # ── FAQ ────────────────────────────────────────────────────────────
    async def list_faq(self, *, category: Optional[str] = None) -> list[FaqItem]:
        stmt = select(FaqItem).where(FaqItem.is_active.is_(True))
        if category:
            stmt = stmt.where(FaqItem.category == category)
        return list(
            (await self.db.execute(stmt.order_by(FaqItem.sort_order, FaqItem.question))).scalars().all()
        )

    async def upsert_faq(self, data: dict, faq_id: Optional[UUID] = None) -> FaqItem:
        if faq_id:
            row = (
                await self.db.execute(select(FaqItem).where(FaqItem.id == faq_id))
            ).scalar_one_or_none()
            if row:
                for k, v in data.items():
                    setattr(row, k, v)
                await self.db.flush()
                return row
        row = FaqItem(**data)
        self.db.add(row)
        await self.db.flush()
        return row

    async def delete_faq(self, faq_id: UUID) -> bool:
        row = (
            await self.db.execute(select(FaqItem).where(FaqItem.id == faq_id))
        ).scalar_one_or_none()
        if not row:
            return False
        await self.db.delete(row)
        await self.db.flush()
        return True
