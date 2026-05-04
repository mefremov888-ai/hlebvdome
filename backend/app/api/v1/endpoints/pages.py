"""Pages API — admin CRUD + publish + version history."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.models.models import PageStatus
from app.schemas.page import (
    PageCreate,
    PageDetailOut,
    PageListOut,
    PageOut,
    PageUpdate,
    PageVersionOut,
    SectionOut,
)
from app.services.page_service import PageService

router = APIRouter()


@router.get("", response_model=PageListOut)
async def list_pages(
    status_filter: Optional[PageStatus] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await PageService(db).list_pages(
        status=status_filter, limit=limit, offset=offset
    )
    return PageListOut(items=[PageOut.model_validate(p) for p in items], total=total)


@router.post("", response_model=PageOut, status_code=status.HTTP_201_CREATED)
async def create_page(
    payload: PageCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    try:
        page = await PageService(db).create(payload.model_dump())
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Slug already exists"
        ) from e
    return PageOut.model_validate(page)


@router.get("/{page_id}", response_model=PageDetailOut)
async def get_page(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    page = await PageService(db).get_by_id(page_id, with_sections=True)
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    sections = sorted(
        [s for s in page.sections if not s.is_deleted], key=lambda s: s.sort_order
    )
    out = PageDetailOut.model_validate(page)
    out.sections = [SectionOut.model_validate(s) for s in sections]
    return out


@router.patch("/{page_id}", response_model=PageOut)
async def update_page(
    page_id: UUID,
    payload: PageUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    data = payload.model_dump(exclude_unset=True)
    try:
        page = await PageService(db).update(page_id, data, actor=actor)
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Slug already exists"
        ) from e
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    return PageOut.model_validate(page)


@router.delete("/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_page(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    if not await PageService(db).delete(page_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{page_id}/publish", response_model=PageOut)
async def publish_page(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    page = await PageService(db).publish(page_id, actor=actor)
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    return PageOut.model_validate(page)


@router.get("/{page_id}/versions", response_model=list[PageVersionOut])
async def list_page_versions(
    page_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    if not await PageService(db).get_by_id(page_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    versions = await PageService(db).list_versions(page_id, limit=limit)
    return [PageVersionOut.model_validate(v) for v in versions]
