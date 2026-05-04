"""Tracking API — public event ingest + admin queries/summary."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.campaign import (
    TrackingEventIn,
    TrackingEventListOut,
    TrackingEventOut,
    TrackingSummaryOut,
)
from app.services.tracking_service import TrackingService

router = APIRouter()


@router.post("/event", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(
    payload: TrackingEventIn,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    client_ip = request.client.host if request.client else None
    forwarded_for = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or client_ip
    await TrackingService(db).record(
        event_name=payload.event_name,
        page_id=payload.page_id,
        session_id=payload.session_id,
        payload=payload.payload,
        ip=forwarded_for,
        user_agent=request.headers.get("user-agent"),
    )
    return {"accepted": True}


@router.get("", response_model=TrackingEventListOut)
async def list_events(
    event_name: Optional[str] = Query(None),
    session_id: Optional[str] = Query(None),
    since_hours: Optional[int] = Query(None, ge=1, le=720),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await TrackingService(db).list(
        event_name=event_name,
        session_id=session_id,
        since_hours=since_hours,
        limit=limit,
        offset=offset,
    )
    return TrackingEventListOut(
        items=[TrackingEventOut.model_validate(e) for e in items], total=total
    )


@router.get("/summary", response_model=TrackingSummaryOut)
async def tracking_summary(
    since_hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    counts = await TrackingService(db).summary(since_hours=since_hours)
    return TrackingSummaryOut(since_hours=since_hours, counts=counts)
