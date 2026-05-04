"""Content API — public + admin CRUD for recipes, blog, seasonal, FAQ."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.content import (
    BlogCreate,
    BlogListOut,
    BlogOut,
    BlogUpdate,
    FaqCreate,
    FaqListOut,
    FaqOut,
    RecipeCreate,
    RecipeListOut,
    RecipeOut,
    RecipeUpdate,
    SeasonalCreate,
    SeasonalListOut,
    SeasonalOut,
    SeasonalUpdate,
)
from app.services.content_service import ContentService

router = APIRouter()


# ─────────────────────────── Recipes ──────────────────────────────────
@router.get("/recipes/public", response_model=RecipeListOut)
async def public_recipes(
    difficulty: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    items, total = await ContentService(db).list_recipes(
        status="published", difficulty=difficulty, search=search, limit=limit, offset=offset
    )
    return RecipeListOut(items=[RecipeOut.model_validate(r) for r in items], total=total)


@router.get("/recipes/public/{slug}", response_model=RecipeOut)
async def public_recipe_detail(slug: str, db: AsyncSession = Depends(get_db)):
    recipe = await ContentService(db).get_recipe_by_slug(slug, only_published=True)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return RecipeOut.model_validate(recipe)


@router.get("/recipes", response_model=RecipeListOut)
async def admin_list_recipes(
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await ContentService(db).list_recipes(
        status=status_filter, limit=limit, offset=offset
    )
    return RecipeListOut(items=[RecipeOut.model_validate(r) for r in items], total=total)


@router.post("/recipes", response_model=RecipeOut, status_code=status.HTTP_201_CREATED)
async def admin_create_recipe(
    payload: RecipeCreate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        recipe = await ContentService(db).create_recipe(payload.model_dump(), actor=actor)
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    return RecipeOut.model_validate(recipe)


@router.patch("/recipes/{recipe_id}", response_model=RecipeOut)
async def admin_update_recipe(
    recipe_id: UUID,
    payload: RecipeUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        recipe = await ContentService(db).update_recipe(
            recipe_id, payload.model_dump(exclude_unset=True), actor=actor
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return RecipeOut.model_validate(recipe)


@router.delete("/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_recipe(
    recipe_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await ContentService(db).delete_recipe(recipe_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─────────────────────────── Blog ─────────────────────────────────────
@router.get("/blog/public", response_model=BlogListOut)
async def public_articles(
    category: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    items, total = await ContentService(db).list_articles(
        status="published", category=category, tag=tag, search=search, limit=limit, offset=offset
    )
    return BlogListOut(items=[BlogOut.model_validate(a) for a in items], total=total)


@router.get("/blog/public/{slug}", response_model=BlogOut)
async def public_article_detail(slug: str, db: AsyncSession = Depends(get_db)):
    article = await ContentService(db).get_article_by_slug(slug, only_published=True)
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")
    return BlogOut.model_validate(article)


@router.get("/blog", response_model=BlogListOut)
async def admin_list_articles(
    status_filter: Optional[str] = Query(None, alias="status"),
    category: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await ContentService(db).list_articles(
        status=status_filter, category=category, limit=limit, offset=offset
    )
    return BlogListOut(items=[BlogOut.model_validate(a) for a in items], total=total)


@router.post("/blog", response_model=BlogOut, status_code=status.HTTP_201_CREATED)
async def admin_create_article(
    payload: BlogCreate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        article = await ContentService(db).create_article(payload.model_dump(), actor=actor)
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    return BlogOut.model_validate(article)


@router.patch("/blog/{article_id}", response_model=BlogOut)
async def admin_update_article(
    article_id: UUID,
    payload: BlogUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        article = await ContentService(db).update_article(
            article_id, payload.model_dump(exclude_unset=True), actor=actor
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")
    return BlogOut.model_validate(article)


@router.delete("/blog/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_article(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await ContentService(db).delete_article(article_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─────────────────────────── Seasonal ─────────────────────────────────
@router.get("/seasonal/public", response_model=SeasonalListOut)
async def public_seasonal(db: AsyncSession = Depends(get_db)):
    items = await ContentService(db).list_seasonal(only_active=True)
    return SeasonalListOut(items=[SeasonalOut.model_validate(s) for s in items])


@router.get("/seasonal/public/{slug}", response_model=SeasonalOut)
async def public_seasonal_detail(slug: str, db: AsyncSession = Depends(get_db)):
    page = await ContentService(db).get_seasonal_by_slug(slug, only_published=True)
    if not page:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seasonal page not found")
    return SeasonalOut.model_validate(page)


@router.get("/seasonal", response_model=SeasonalListOut)
async def admin_list_seasonal(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items = await ContentService(db).list_seasonal(status=status_filter)
    return SeasonalListOut(items=[SeasonalOut.model_validate(s) for s in items])


@router.post("/seasonal", response_model=SeasonalOut, status_code=status.HTTP_201_CREATED)
async def admin_create_seasonal(
    payload: SeasonalCreate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        page = await ContentService(db).create_seasonal(payload.model_dump(), actor=actor)
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    return SeasonalOut.model_validate(page)


@router.patch("/seasonal/{seasonal_id}", response_model=SeasonalOut)
async def admin_update_seasonal(
    seasonal_id: UUID,
    payload: SeasonalUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    try:
        page = await ContentService(db).update_seasonal(
            seasonal_id, payload.model_dump(exclude_unset=True), actor=actor
        )
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists") from e
    if not page:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seasonal page not found")
    return SeasonalOut.model_validate(page)


@router.delete("/seasonal/{seasonal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_seasonal(
    seasonal_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await ContentService(db).delete_seasonal(seasonal_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seasonal page not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─────────────────────────── FAQ ──────────────────────────────────────
@router.get("/faq/public", response_model=FaqListOut)
async def public_faq(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    items = await ContentService(db).list_faq(category=category)
    return FaqListOut(items=[FaqOut.model_validate(f) for f in items])


@router.post("/faq", response_model=FaqOut, status_code=status.HTTP_201_CREATED)
async def admin_create_faq(
    payload: FaqCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = await ContentService(db).upsert_faq(payload.model_dump())
    return FaqOut.model_validate(row)


@router.patch("/faq/{faq_id}", response_model=FaqOut)
async def admin_update_faq(
    faq_id: UUID,
    payload: FaqCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = await ContentService(db).upsert_faq(payload.model_dump(), faq_id=faq_id)
    return FaqOut.model_validate(row)


@router.delete("/faq/{faq_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_faq(
    faq_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    ok = await ContentService(db).delete_faq(faq_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ item not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
