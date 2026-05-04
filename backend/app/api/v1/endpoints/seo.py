"""SEO API — schema.org generation, on-page audit, redirects, sitemap data."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.seo import (
    AuditResultOut,
    RedirectCreate,
    RedirectListOut,
    RedirectLookupResponse,
    RedirectOut,
    SchemaOrgRequest,
    SchemaOrgResponse,
    SitemapDataOut,
    SitemapEntry,
)
from app.services.content_service import ContentService
from app.services.product_service import ProductService
from app.services.seo_service import SeoService, schema_faq

router = APIRouter()


# ── Schema.org ────────────────────────────────────────────────────────
@router.post("/schemas", response_model=SchemaOrgResponse)
async def get_schema_org(
    payload: SchemaOrgRequest,
    request_url: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    site_url = request_url or "https://uva-hleb.ru"
    page_type = payload.page_type.lower()

    if page_type == "homepage":
        return SchemaOrgResponse(schemas=SeoService.schemas_for_homepage(site_url=site_url))

    if page_type == "product":
        if not payload.slug:
            raise HTTPException(status_code=400, detail="slug required for product schema")
        product = await ProductService(db).get_product_by_slug(payload.slug)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return SchemaOrgResponse(schemas=SeoService.schemas_for_product(product, site_url=site_url))

    if page_type == "recipe":
        if not payload.slug:
            raise HTTPException(status_code=400, detail="slug required for recipe schema")
        recipe = await ContentService(db).get_recipe_by_slug(payload.slug, only_published=False)
        if not recipe:
            raise HTTPException(status_code=404, detail="Recipe not found")
        return SchemaOrgResponse(schemas=SeoService.schemas_for_recipe(recipe, site_url=site_url))

    if page_type == "article":
        if not payload.slug:
            raise HTTPException(status_code=400, detail="slug required for article schema")
        article = await ContentService(db).get_article_by_slug(payload.slug, only_published=False)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        return SchemaOrgResponse(schemas=SeoService.schemas_for_article(article, site_url=site_url))

    if page_type == "faq":
        items = await ContentService(db).list_faq()
        return SchemaOrgResponse(
            schemas=[schema_faq([{"question": f.question, "answer": f.answer} for f in items])]
        )

    raise HTTPException(status_code=400, detail=f"Unknown page_type: {page_type}")


# ── Audit ─────────────────────────────────────────────────────────────
@router.post("/audit/{page_id}", response_model=AuditResultOut)
async def run_page_audit(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    audit = await SeoService(db).audit_page(page_id)
    if not audit:
        raise HTTPException(status_code=404, detail="Page not found")
    return AuditResultOut.model_validate(audit)


@router.get("/audit/{page_id}/latest", response_model=AuditResultOut)
async def latest_page_audit(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    audit = await SeoService(db).latest_audit(page_id)
    if not audit:
        raise HTTPException(status_code=404, detail="No audit found for this page")
    return AuditResultOut.model_validate(audit)


# ── Redirects ─────────────────────────────────────────────────────────
@router.get("/redirects", response_model=RedirectListOut)
async def list_redirects(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    rows = await SeoService(db).list_redirects()
    return RedirectListOut(items=[RedirectOut.model_validate(r) for r in rows])


@router.post("/redirects", response_model=RedirectOut, status_code=status.HTTP_201_CREATED)
async def create_redirect(
    payload: RedirectCreate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    row = await SeoService(db).upsert_redirect(payload.model_dump(), actor=actor)
    return RedirectOut.model_validate(row)


@router.delete("/redirects/{redirect_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_redirect(
    redirect_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await SeoService(db).delete_redirect(redirect_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Redirect not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/redirects/lookup", response_model=Optional[RedirectLookupResponse])
async def lookup_redirect(
    source: str = Query(..., description="Source path to look up"),
    db: AsyncSession = Depends(get_db),
):
    """Public — used by Next.js middleware to check for active redirects."""
    row = await SeoService(db).lookup_redirect(source)
    if not row:
        return None
    return RedirectLookupResponse(target=row.target_path, status_code=row.status_code)


# ── Sitemap data ──────────────────────────────────────────────────────
@router.get("/sitemap-data", response_model=SitemapDataOut)
async def sitemap_data(db: AsyncSession = Depends(get_db)):
    """Public — Next.js sitemap.ts pulls all published slugs from here."""
    data = await SeoService(db).sitemap_data()
    return SitemapDataOut(
        pages=[SitemapEntry(**e) for e in data["pages"]],
        products=[SitemapEntry(**e) for e in data["products"]],
        recipes=[SitemapEntry(**e) for e in data["recipes"]],
        articles=[SitemapEntry(**e) for e in data["articles"]],
    )
