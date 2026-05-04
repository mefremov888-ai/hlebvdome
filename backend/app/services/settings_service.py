"""Settings Service — key/value site configuration store."""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import SiteSetting
from app.services.audit_service import AuditService


class SettingsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, key: str) -> Optional[SiteSetting]:
        stmt = select(SiteSetting).where(SiteSetting.key == key)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def list(self, *, category: Optional[str] = None) -> list[SiteSetting]:
        stmt = select(SiteSetting)
        if category:
            stmt = stmt.where(SiteSetting.category == category)
        stmt = stmt.order_by(SiteSetting.category, SiteSetting.key)
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_value(self, key: str, default: Any = None) -> Any:
        row = await self.get(key)
        return row.value if row else default

    async def set(
        self,
        key: str,
        value: Any,
        *,
        category: str = "general",
        description: Optional[str] = None,
        actor: str = "system",
    ) -> SiteSetting:
        row = await self.get(key)
        if row is None:
            row = SiteSetting(key=key, value=value, category=category, description=description)
            self.db.add(row)
            await self.db.flush()
            await AuditService(self.db).log(
                actor=actor,
                action="setting.created",
                entity_type="site_setting",
                entity_id=row.id,
                new_value={"key": key, "value": value},
            )
            return row

        old_value = row.value
        row.value = value
        if description is not None:
            row.description = description
        if category:
            row.category = category
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor,
            action="setting.updated",
            entity_type="site_setting",
            entity_id=row.id,
            old_value={"value": old_value},
            new_value={"value": value},
        )
        return row

    async def public_settings(self) -> dict[str, Any]:
        """Returns settings safe to expose to anonymous frontends.

        We expose anything in categories: 'site', 'contacts', 'social', 'features'.
        """
        rows = await self.list()
        public_categories = {"site", "contacts", "social", "features", "general"}
        return {r.key: r.value for r in rows if (r.category or "general") in public_categories}
