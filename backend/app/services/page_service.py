"""Page Service — pages CRUD with versioning + publish flow."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.models import Page, PageStatus, PageVersion, Section


class PageService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Queries ────────────────────────────────────────────────────────
    async def list_pages(
        self,
        *,
        status: Optional[PageStatus] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Page], int]:
        base = select(Page).where(Page.is_deleted.is_(False))
        if status is not None:
            base = base.where(Page.status == status)

        total = (
            await self.db.execute(
                select(func.count()).select_from(base.subquery())
            )
        ).scalar_one()

        stmt = base.order_by(Page.title).limit(limit).offset(offset)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, int(total or 0)

    async def get_by_id(self, page_id: UUID, *, with_sections: bool = False) -> Optional[Page]:
        stmt = select(Page).where(Page.id == page_id, Page.is_deleted.is_(False))
        if with_sections:
            stmt = stmt.options(selectinload(Page.sections))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_by_slug(self, slug: str, *, with_sections: bool = False) -> Optional[Page]:
        stmt = select(Page).where(Page.slug == slug, Page.is_deleted.is_(False))
        if with_sections:
            stmt = stmt.options(selectinload(Page.sections))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_published_by_slug(self, slug: str) -> Optional[Page]:
        """Public lookup — only returns published, non-deleted pages with sections."""
        stmt = (
            select(Page)
            .where(
                Page.slug == slug,
                Page.is_deleted.is_(False),
                Page.status == PageStatus.PUBLISHED,
            )
            .options(selectinload(Page.sections))
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    # ── Mutations ──────────────────────────────────────────────────────
    async def create(self, data: dict) -> Page:
        page = Page(**data)
        self.db.add(page)
        await self.db.flush()
        return page

    def _snapshot_dict(self, page: Page) -> dict:
        return {
            "slug": page.slug,
            "title": page.title,
            "description": page.description,
            "status": page.status.value if page.status else None,
            "layout_config": page.layout_config,
            "seo_meta": page.seo_meta,
            "campaign_config": page.campaign_config,
            "design_tokens": page.design_tokens,
            "tracking_config": page.tracking_config,
        }

    async def update(
        self, page_id: UUID, data: dict, *, actor: str = "system"
    ) -> Optional[Page]:
        page = await self.get_by_id(page_id)
        if not page:
            return None

        before = self._snapshot_dict(page)
        change_description = data.pop("change_description", None)

        for key, value in data.items():
            setattr(page, key, value)

        page.version = (page.version or 1) + 1

        after = self._snapshot_dict(page)
        diff = {k: {"before": before[k], "after": after[k]}
                for k in after if before.get(k) != after.get(k)}

        version = PageVersion(
            page_id=page.id,
            version=page.version,
            snapshot=after,
            diff=diff,
            changed_by=actor,
            change_type="update",
            change_description=change_description,
        )
        self.db.add(version)

        await self.db.flush()
        await self.db.refresh(page)
        return page

    async def publish(self, page_id: UUID, *, actor: str = "system") -> Optional[Page]:
        page = await self.get_by_id(page_id)
        if not page:
            return None
        page.status = PageStatus.PUBLISHED
        page.published_at = datetime.now(timezone.utc)
        page.version = (page.version or 1) + 1

        version = PageVersion(
            page_id=page.id,
            version=page.version,
            snapshot=self._snapshot_dict(page),
            changed_by=actor,
            change_type="publish",
            change_description="Published",
        )
        self.db.add(version)

        await self.db.flush()
        await self.db.refresh(page)
        return page

    async def delete(self, page_id: UUID) -> bool:
        page = await self.get_by_id(page_id)
        if not page:
            return False
        page.is_deleted = True
        page.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True

    async def list_versions(
        self, page_id: UUID, *, limit: int = 50
    ) -> list[PageVersion]:
        stmt = (
            select(PageVersion)
            .where(PageVersion.page_id == page_id)
            .order_by(PageVersion.version.desc())
            .limit(limit)
        )
        return list((await self.db.execute(stmt)).scalars().all())
