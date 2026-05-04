"""Audit API — read-only access to the append-only audit log."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.audit import AuditLogListOut, AuditLogOut
from app.services.audit_service import AuditService

router = APIRouter()


@router.get("", response_model=AuditLogListOut)
async def list_audit_log(
    entity_type: Optional[str] = Query(None),
    entity_id: Optional[UUID] = Query(None),
    action: Optional[str] = Query(None),
    actor: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await AuditService(db).list(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        actor=actor,
        limit=limit,
        offset=offset,
    )
    return AuditLogListOut(
        items=[AuditLogOut.model_validate(item) for item in items], total=total
    )
