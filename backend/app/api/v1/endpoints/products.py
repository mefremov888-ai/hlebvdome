"""Products API — public catalog + admin CRUD for products & categories."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.product import (
    ProductCategoryCreate,
    ProductCategoryListOut,
    ProductCategoryOut,
    ProductCategoryUpdate,
    ProductCreate,
    ProductListOut,
    ProductOut,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter()


# ── Public catalog ─────────────────────────────────────────────────────
@router.get("/catalog", response_model=ProductListOut)
async def public_catalog(
    category: Optional[str] = Query(None, description="Category slug"),
    featured: Optional[bool] = Query(None),
    in_stock: Optional[bool] = Query(None),
    is_new: Optional[bool] = Query(None),
    limit: int = Query(24, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    items, total = await ProductService(db).list_products(
        category_slug=category,
        featured=featured,
        in_stock=in_stock,
        is_new=is_new,
        limit=limit,
        offset=offset,
    )
    return ProductListOut(items=[ProductOut.model_validate(p) for p in items], total=total)


@router.get("/catalog/{slug}", response_model=ProductOut)
async def public_product_detail(slug: str, db: AsyncSession = Depends(get_db)):
    product = await ProductService(db).get_product_by_slug(slug)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductOut.model_validate(product)


@router.get("/categories", response_model=ProductCategoryListOut)
async def public_categories(db: AsyncSession = Depends(get_db)):
    categories = await ProductService(db).list_categories()
    return ProductCategoryListOut(items=[ProductCategoryOut.model_validate(c) for c in categories])


# ── Admin: products ────────────────────────────────────────────────────
@router.get("", response_model=ProductListOut)
async def admin_list_products(
    category: Optional[str] = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await ProductService(db).list_products(
        category_slug=category, limit=limit, offset=offset
    )
    return ProductListOut(items=[ProductOut.model_validate(p) for p in items], total=total)


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def admin_create_product(
    payload: ProductCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    try:
        product = await ProductService(db).create_product(payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    return ProductOut.model_validate(product)


@router.get("/{product_id}", response_model=ProductOut)
async def admin_get_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    product = await ProductService(db).get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductOut.model_validate(product)


@router.patch("/{product_id}", response_model=ProductOut)
async def admin_update_product(
    product_id: UUID,
    payload: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    data = payload.model_dump(exclude_unset=True)
    try:
        product = await ProductService(db).update_product(product_id, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductOut.model_validate(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    ok = await ProductService(db).delete_product(product_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Admin: categories ──────────────────────────────────────────────────
@router.post("/categories", response_model=ProductCategoryOut, status_code=status.HTTP_201_CREATED)
async def admin_create_category(
    payload: ProductCategoryCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    try:
        category = await ProductService(db).create_category(payload.model_dump())
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    return ProductCategoryOut.model_validate(category)


@router.patch("/categories/{category_id}", response_model=ProductCategoryOut)
async def admin_update_category(
    category_id: UUID,
    payload: ProductCategoryUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    data = payload.model_dump(exclude_unset=True)
    try:
        category = await ProductService(db).update_category(category_id, data)
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return ProductCategoryOut.model_validate(category)


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_category(
    category_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    ok = await ProductService(db).delete_category(category_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
