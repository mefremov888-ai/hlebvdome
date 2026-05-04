"""Public API — page render, redirects, sitemap data."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.page import PageRenderOut, SectionOut
from app.services.page_service import PageService

router = APIRouter()


@router.get("/render", response_model=PageRenderOut)
async def render_page(
    slug: str = Query(..., description='Page slug; "/" for homepage'),
    db: AsyncSession = Depends(get_db),
):
    """Public page render — only returns published, non-deleted pages."""
    page = await PageService(db).get_published_by_slug(slug)
    if not page:
        # Try lookup with leading slash dropped (so /about and "about" both work)
        if slug != "/" and not slug.startswith("/"):
            page = await PageService(db).get_published_by_slug("/" + slug)
        if not page and slug.startswith("/") and len(slug) > 1:
            page = await PageService(db).get_published_by_slug(slug[1:])
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    sections = sorted(
        [s for s in page.sections if not s.is_deleted and s.visible],
        key=lambda s: s.sort_order,
    )
    out = PageRenderOut.model_validate(page)
    out.sections = [SectionOut.model_validate(s) for s in sections]
    return out
