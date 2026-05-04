"""Leads API — public form submission + admin list/filter/status."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.models.models import LeadStatus
from app.schemas.lead import (
    FormDefinitionListOut,
    FormDefinitionOut,
    LeadListOut,
    LeadOut,
    LeadStatusUpdate,
    LeadSubmitRequest,
)
from app.services.lead_service import LeadService

router = APIRouter()


# ── Public ────────────────────────────────────────────────────────────
@router.post("/submit", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
async def submit_lead(
    payload: LeadSubmitRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    if not payload.consent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Требуется согласие на обработку персональных данных (152-ФЗ)",
        )
    if not (payload.phone or payload.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите телефон или email для связи",
        )
    lead = await LeadService(db).submit(
        form_slug=payload.form_slug,
        name=payload.name,
        phone=payload.phone,
        email=payload.email,
        message=payload.message,
        form_data=payload.form_data,
        source=payload.source,
        utm={
            "utm_source": payload.utm_source,
            "utm_medium": payload.utm_medium,
            "utm_campaign": payload.utm_campaign,
            "utm_term": payload.utm_term,
            "utm_content": payload.utm_content,
        },
        referrer=payload.referrer or request.headers.get("referer"),
        landing_page=payload.landing_page,
    )
    return LeadOut.model_validate(lead)


@router.get("/forms", response_model=FormDefinitionListOut)
async def public_list_forms(db: AsyncSession = Depends(get_db)):
    forms = [f for f in await LeadService(db).list_forms() if f.is_active]
    return FormDefinitionListOut(items=[FormDefinitionOut.model_validate(f) for f in forms])


# ── Admin ─────────────────────────────────────────────────────────────
@router.get("", response_model=LeadListOut)
async def admin_list_leads(
    status_filter: Optional[LeadStatus] = Query(None, alias="status"),
    source: Optional[str] = Query(None),
    search: Optional[str] = Query(None, max_length=128),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await LeadService(db).list(
        status=status_filter, source=source, search=search, limit=limit, offset=offset
    )
    return LeadListOut(items=[LeadOut.model_validate(l) for l in items], total=total)


@router.get("/{lead_id}", response_model=LeadOut)
async def admin_get_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    lead = await LeadService(db).get(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return LeadOut.model_validate(lead)


@router.patch("/{lead_id}/status", response_model=LeadOut)
async def admin_update_lead_status(
    lead_id: UUID,
    payload: LeadStatusUpdate,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    lead = await LeadService(db).update_status(lead_id, payload.status, actor=actor)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return LeadOut.model_validate(lead)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_lead(
    lead_id: UUID,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    ok = await LeadService(db).delete(lead_id, actor=actor)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
