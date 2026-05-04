"""Tracking Service — append client-side analytics events to TrackingEvent."""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import TrackingEvent


def hash_ip(ip: Optional[str]) -> Optional[str]:
    if not ip:
        return None
    return hashlib.sha256(ip.encode("utf-8")).hexdigest()[:32]


class TrackingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def record(
        self,
        *,
        event_name: str,
        page_id: Optional[UUID] = None,
        session_id: Optional[str] = None,
        payload: Optional[dict[str, Any]] = None,
        ip: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> TrackingEvent:
        event = TrackingEvent(
            event_name=event_name,
            page_id=page_id,
            session_id=session_id,
            payload=payload or {},
            ip_hash=hash_ip(ip),
            user_agent=(user_agent or "")[:512] or None,
        )
        self.db.add(event)
        await self.db.flush()
        return event

    async def list(
        self,
        *,
        event_name: Optional[str] = None,
        session_id: Optional[str] = None,
        since_hours: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[TrackingEvent], int]:
        base = select(TrackingEvent)
        if event_name:
            base = base.where(TrackingEvent.event_name == event_name)
        if session_id:
            base = base.where(TrackingEvent.session_id == session_id)
        if since_hours:
            cutoff = datetime.now(timezone.utc) - timedelta(hours=since_hours)
            base = base.where(TrackingEvent.created_at >= cutoff)

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(TrackingEvent.created_at)).limit(limit).offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def summary(self, *, since_hours: int = 24) -> dict[str, int]:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=since_hours)
        rows = (
            await self.db.execute(
                select(TrackingEvent.event_name, func.count())
                .where(TrackingEvent.created_at >= cutoff)
                .group_by(TrackingEvent.event_name)
            )
        ).all()
        return {row[0]: int(row[1]) for row in rows}
