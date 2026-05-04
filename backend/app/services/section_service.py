"""Section Service — page sections CRUD + reorder."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Section


class SectionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_for_page(self, page_id: UUID) -> list[Section]:
        stmt = (
            select(Section)
            .where(Section.page_id == page_id, Section.is_deleted.is_(False))
            .order_by(Section.sort_order)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def get(self, section_id: UUID) -> Optional[Section]:
        stmt = select(Section).where(
            Section.id == section_id, Section.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create(self, page_id: UUID, data: dict) -> Section:
        section = Section(page_id=page_id, **data)
        self.db.add(section)
        await self.db.flush()
        await self.db.refresh(section)
        return section

    async def update(self, section_id: UUID, data: dict) -> Optional[Section]:
        section = await self.get(section_id)
        if not section:
            return None
        for key, value in data.items():
            setattr(section, key, value)
        await self.db.flush()
        await self.db.refresh(section)
        return section

    async def delete(self, section_id: UUID) -> bool:
        section = await self.get(section_id)
        if not section:
            return False
        section.is_deleted = True
        section.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True

    async def reorder(
        self, page_id: UUID, items: list[tuple[UUID, int]]
    ) -> list[Section]:
        ids = [sid for sid, _ in items]
        stmt = select(Section).where(
            Section.page_id == page_id,
            Section.id.in_(ids),
            Section.is_deleted.is_(False),
        )
        sections = {s.id: s for s in (await self.db.execute(stmt)).scalars().all()}
        for sid, order in items:
            if sid in sections:
                sections[sid].sort_order = order
        await self.db.flush()
        # Refresh updated_at on each
        for s in sections.values():
            await self.db.refresh(s)
        return await self.list_for_page(page_id)
