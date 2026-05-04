"""SEO Keywords API — admin CRUD + clustering."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.models.seo_models import KeywordFrequency, KeywordIntent
from app.schemas.keyword import (
    ClusterListOut,
    ClusterOut,
    KeywordBulkImport,
    KeywordCreate,
    KeywordListOut,
    KeywordOut,
    KeywordUpdate,
    PageKeywordAssign,
)
from app.services.keyword_service import KeywordService

router = APIRouter()


@router.get("", response_model=KeywordListOut)
async def list_keywords(
    cluster_id: Optional[UUID] = Query(None),
    intent: Optional[KeywordIntent] = Query(None),
    band: Optional[KeywordFrequency] = Query(None),
    is_geo: Optional[bool] = Query(None),
    search: Optional[str] = Query(None, max_length=128),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await KeywordService(db).list(
        cluster_id=cluster_id,
        intent=intent,
        band=band,
        is_geo=is_geo,
        search=search,
        limit=limit,
        offset=offset,
    )
    return KeywordListOut(items=[KeywordOut.model_validate(k) for k in items], total=total)


@router.post("", response_model=KeywordOut, status_code=status.HTTP_201_CREATED)
async def create_keyword(
    payload: KeywordCreate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    row = await KeywordService(db).upsert(payload.model_dump(), actor=actor)
    return KeywordOut.model_validate(row)


@router.post("/bulk-import", response_model=dict)
async def bulk_import(
    payload: KeywordBulkImport,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    added = await KeywordService(db).bulk_import(
        [item.model_dump() for item in payload.items], actor=actor
    )
    return {"added": added}


@router.patch("/{keyword_id}", response_model=KeywordOut)
async def update_keyword(
    keyword_id: UUID,
    payload: KeywordUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    existing = await KeywordService(db).get(keyword_id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Keyword not found")
    data = payload.model_dump(exclude_unset=True)
    data["keyword"] = data.get("keyword") or existing.keyword
    row = await KeywordService(db).upsert(data, actor=actor)
    return KeywordOut.model_validate(row)


@router.delete("/{keyword_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_keyword(
    keyword_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await KeywordService(db).delete(keyword_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Keyword not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Clusters ──────────────────────────────────────────────────────────
@router.get("/clusters/all", response_model=ClusterListOut)
async def list_clusters(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    rows = await KeywordService(db).list_clusters()
    return ClusterListOut(items=[ClusterOut.model_validate(r) for r in rows])


@router.post("/clusters/auto", response_model=dict)
async def auto_cluster(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    created = await KeywordService(db).auto_cluster()
    return {"created": created}


@router.post("/page-assign", response_model=dict)
async def assign_to_page(
    payload: PageKeywordAssign,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = await KeywordService(db).assign_to_page(
        page_id=payload.page_id,
        keyword_id=payload.keyword_id,
        is_primary=payload.is_primary,
    )
    return {"id": str(row.id), "is_primary": row.is_primary}
