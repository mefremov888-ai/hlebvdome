"""Lead Service — capture form submissions, list/filter for admin, status updates."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import FormDefinition, Lead, LeadStatus
from app.services.audit_service import AuditService
from app.services.notification_service import NotificationService

PHONE_RE = re.compile(r"[^\d+]")


def normalize_phone(phone: Optional[str]) -> Optional[str]:
    if not phone:
        return None
    cleaned = PHONE_RE.sub("", phone)
    if cleaned.startswith("8") and len(cleaned) == 11:
        cleaned = "+7" + cleaned[1:]
    elif cleaned.startswith("7") and len(cleaned) == 11:
        cleaned = "+" + cleaned
    return cleaned or None


class LeadService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Form definitions ───────────────────────────────────────────────
    async def list_forms(self) -> list[FormDefinition]:
        stmt = select(FormDefinition).where(FormDefinition.is_deleted.is_(False)).order_by(
            FormDefinition.name
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_form_by_slug(self, slug: str) -> Optional[FormDefinition]:
        stmt = select(FormDefinition).where(
            FormDefinition.slug == slug,
            FormDefinition.is_deleted.is_(False),
            FormDefinition.is_active.is_(True),
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    # ── Lead ingest ────────────────────────────────────────────────────
    async def submit(
        self,
        *,
        form_slug: Optional[str],
        name: Optional[str],
        phone: Optional[str],
        email: Optional[str],
        message: Optional[str],
        form_data: Optional[dict[str, Any]] = None,
        source: Optional[str] = None,
        utm: Optional[dict[str, Any]] = None,
        referrer: Optional[str] = None,
        landing_page: Optional[str] = None,
    ) -> Lead:
        utm = utm or {}
        form = None
        if form_slug:
            form = await self.get_form_by_slug(form_slug)
        lead = Lead(
            form_id=form.id if form else None,
            name=(name or "").strip() or None,
            phone=normalize_phone(phone),
            email=(email or "").strip().lower() or None,
            message=(message or "").strip() or None,
            form_data=form_data or {},
            source=source,
            utm_source=utm.get("utm_source"),
            utm_medium=utm.get("utm_medium"),
            utm_campaign=utm.get("utm_campaign"),
            utm_term=utm.get("utm_term"),
            utm_content=utm.get("utm_content"),
            referrer=referrer,
            landing_page=landing_page,
        )
        self.db.add(lead)
        await self.db.flush()

        # Fire-and-forget notification + audit (await — outer middleware commits)
        try:
            await NotificationService().notify_new_lead(
                {
                    "id": str(lead.id),
                    "name": lead.name,
                    "phone": lead.phone,
                    "email": lead.email,
                    "message": lead.message,
                    "source": lead.source,
                    "utm_source": lead.utm_source,
                    "utm_medium": lead.utm_medium,
                    "utm_campaign": lead.utm_campaign,
                }
            )
        except Exception:
            # never block form submission on a notification failure
            pass

        await AuditService(self.db).log(
            actor="public",
            action="lead.created",
            entity_type="lead",
            entity_id=lead.id,
            new_value={
                "name": lead.name,
                "phone": lead.phone,
                "email": lead.email,
                "source": lead.source,
            },
        )
        return lead

    # ── Admin queries ──────────────────────────────────────────────────
    async def list(
        self,
        *,
        status: Optional[LeadStatus] = None,
        source: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Lead], int]:
        base = select(Lead).where(Lead.is_deleted.is_(False))
        if status:
            base = base.where(Lead.status == status)
        if source:
            base = base.where(Lead.source == source)
        if search:
            like = f"%{search.lower()}%"
            base = base.where(
                func.lower(func.coalesce(Lead.name, "")).like(like)
                | func.lower(func.coalesce(Lead.phone, "")).like(like)
                | func.lower(func.coalesce(Lead.email, "")).like(like)
            )

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(Lead.created_at)).limit(limit).offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def get(self, lead_id: UUID) -> Optional[Lead]:
        stmt = select(Lead).where(Lead.id == lead_id, Lead.is_deleted.is_(False))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def update_status(
        self, lead_id: UUID, new_status: LeadStatus, *, actor: str
    ) -> Optional[Lead]:
        lead = await self.get(lead_id)
        if not lead:
            return None
        old_status = lead.status
        lead.status = new_status
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor,
            action="lead.status_changed",
            entity_type="lead",
            entity_id=lead.id,
            old_value={"status": old_status.value if old_status else None},
            new_value={"status": new_status.value},
        )
        return lead

    async def delete(self, lead_id: UUID, *, actor: str) -> bool:
        lead = await self.get(lead_id)
        if not lead:
            return False
        lead.is_deleted = True
        lead.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor,
            action="lead.deleted",
            entity_type="lead",
            entity_id=lead.id,
        )
        return True
