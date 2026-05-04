"""Sections API — admin CRUD nested under /pages/{page_id}/sections."""
from __future__ import annotations
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.page import (
    SectionCreate,
    SectionOut,
    SectionReorderRequest,
    SectionUpdate,
)
from app.services.page_service import PageService
from app.services.section_service import SectionService

router = APIRouter()


@router.get("/{page_id}/sections", response_model=list[SectionOut])
async def list_sections(
    page_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    if not await PageService(db).get_by_id(page_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    sections = await SectionService(db).list_for_page(page_id)
    return [SectionOut.model_validate(s) for s in sections]


@router.post(
    "/{page_id}/sections",
    response_model=SectionOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_section(
    page_id: UUID,
    payload: SectionCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    if not await PageService(db).get_by_id(page_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    section = await SectionService(db).create(page_id, payload.model_dump())
    return SectionOut.model_validate(section)


@router.patch("/{page_id}/sections/{section_id}", response_model=SectionOut)
async def update_section(
    page_id: UUID,
    section_id: UUID,
    payload: SectionUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    section = await SectionService(db).get(section_id)
    if not section or section.page_id != page_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Section not found"
        )
    section = await SectionService(db).update(
        section_id, payload.model_dump(exclude_unset=True)
    )
    return SectionOut.model_validate(section)


@router.delete(
    "/{page_id}/sections/{section_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_section(
    page_id: UUID,
    section_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    section = await SectionService(db).get(section_id)
    if not section or section.page_id != page_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Section not found"
        )
    await SectionService(db).delete(section_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{page_id}/sections/reorder", response_model=list[SectionOut]
)
async def reorder_sections(
    page_id: UUID,
    payload: SectionReorderRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    if not await PageService(db).get_by_id(page_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Page not found"
        )
    items = [(item.id, item.sort_order) for item in payload.items]
    sections = await SectionService(db).reorder(page_id, items)
    return [SectionOut.model_validate(s) for s in sections]
