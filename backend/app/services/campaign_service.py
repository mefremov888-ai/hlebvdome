"""Campaign Service — UTM-tagged campaigns + lead/order attribution metrics."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Campaign, Lead
from app.models.order_models import Order
from app.services.audit_service import AuditService


class CampaignService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list(
        self, *, limit: int = 50, offset: int = 0
    ) -> tuple[list[Campaign], int]:
        base = select(Campaign).where(Campaign.is_deleted.is_(False))
        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(Campaign.created_at)).limit(limit).offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def get(self, campaign_id: UUID) -> Optional[Campaign]:
        stmt = select(Campaign).where(Campaign.id == campaign_id, Campaign.is_deleted.is_(False))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Optional[Campaign]:
        stmt = select(Campaign).where(Campaign.slug == slug, Campaign.is_deleted.is_(False))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create(self, data: dict, *, actor: str) -> Campaign:
        campaign = Campaign(**data)
        self.db.add(campaign)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="campaign.created", entity_type="campaign", entity_id=campaign.id
        )
        return campaign

    async def update(self, campaign_id: UUID, data: dict, *, actor: str) -> Optional[Campaign]:
        campaign = await self.get(campaign_id)
        if not campaign:
            return None
        for k, v in data.items():
            setattr(campaign, k, v)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="campaign.updated", entity_type="campaign", entity_id=campaign.id
        )
        return campaign

    async def delete(self, campaign_id: UUID, *, actor: str) -> bool:
        campaign = await self.get(campaign_id)
        if not campaign:
            return False
        campaign.is_deleted = True
        campaign.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="campaign.deleted", entity_type="campaign", entity_id=campaign.id
        )
        return True

    async def metrics(self, campaign_id: UUID) -> dict[str, Any]:
        campaign = await self.get(campaign_id)
        if not campaign:
            return {}
        leads_count = (
            await self.db.execute(
                select(func.count())
                .select_from(Lead)
                .where(Lead.campaign_id == campaign_id, Lead.is_deleted.is_(False))
            )
        ).scalar_one()
        orders_q = select(Order).where(Order.is_deleted.is_(False))
        if campaign.utm_source:
            orders_q = orders_q.where(Order.utm_source == campaign.utm_source)
        if campaign.utm_campaign:
            orders_q = orders_q.where(Order.utm_campaign == campaign.utm_campaign)
        orders_count = (
            await self.db.execute(select(func.count()).select_from(orders_q.subquery()))
        ).scalar_one()
        revenue = (
            await self.db.execute(select(func.coalesce(func.sum(Order.total), 0)).select_from(orders_q.subquery()))
        ).scalar_one()
        return {
            "leads": int(leads_count or 0),
            "orders": int(orders_count or 0),
            "revenue": float(revenue or 0),
        }
