"""Audit Service — append-only structured log of admin/system actions."""
from __future__ import annotations

from typing import Any, Optional
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import AuditLog


class AuditService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def log(
        self,
        *,
        actor: str,
        action: str,
        entity_type: str,
        entity_id: Optional[UUID] = None,
        old_value: Optional[dict[str, Any]] = None,
        new_value: Optional[dict[str, Any]] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> AuditLog:
        entry = AuditLog(
            actor=actor,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            audit_metadata=metadata,
        )
        self.db.add(entry)
        await self.db.flush()
        return entry

    async def list(
        self,
        *,
        entity_type: Optional[str] = None,
        entity_id: Optional[UUID] = None,
        action: Optional[str] = None,
        actor: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[AuditLog], int]:
        base = select(AuditLog)
        if entity_type:
            base = base.where(AuditLog.entity_type == entity_type)
        if entity_id:
            base = base.where(AuditLog.entity_id == entity_id)
        if action:
            base = base.where(AuditLog.action == action)
        if actor:
            base = base.where(AuditLog.actor == actor)

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(AuditLog.created_at)).limit(limit).offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)
