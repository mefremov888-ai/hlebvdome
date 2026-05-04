"""Keyword Service — SEO keywords CRUD + lightweight clustering."""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Optional
from uuid import UUID

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.seo_models import (
    KeywordFrequency,
    KeywordIntent,
    SeoKeyword,
    SeoKeywordCluster,
    SeoPageKeyword,
)
from app.services.audit_service import AuditService

WORD_RE = re.compile(r"[а-яёa-z0-9]+", re.IGNORECASE)


def normalize_keyword(keyword: str) -> str:
    """Lowercase and strip extra whitespace + punctuation."""
    tokens = WORD_RE.findall(keyword.lower())
    return " ".join(tokens)


def frequency_band(freq: Optional[int]) -> Optional[KeywordFrequency]:
    if freq is None:
        return None
    if freq >= 1000:
        return KeywordFrequency.HIGH
    if freq >= 100:
        return KeywordFrequency.MEDIUM
    if freq >= 10:
        return KeywordFrequency.LOW
    return KeywordFrequency.MICRO


class KeywordService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Keywords ───────────────────────────────────────────────────────
    async def list(
        self,
        *,
        cluster_id: Optional[UUID] = None,
        intent: Optional[KeywordIntent] = None,
        band: Optional[KeywordFrequency] = None,
        is_geo: Optional[bool] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[SeoKeyword], int]:
        base = select(SeoKeyword)
        if cluster_id:
            base = base.where(SeoKeyword.cluster_id == cluster_id)
        if intent:
            base = base.where(SeoKeyword.intent == intent)
        if band:
            base = base.where(SeoKeyword.frequency_band == band)
        if is_geo is not None:
            base = base.where(SeoKeyword.is_geo.is_(is_geo))
        if search:
            like = f"%{search.lower()}%"
            base = base.where(func.lower(SeoKeyword.keyword).like(like))

        total = (
            await self.db.execute(select(func.count()).select_from(base.subquery()))
        ).scalar_one()
        items = list(
            (
                await self.db.execute(
                    base.order_by(desc(SeoKeyword.frequency_exact).nullslast(), SeoKeyword.keyword)
                    .limit(limit)
                    .offset(offset)
                )
            )
            .scalars()
            .all()
        )
        return items, int(total or 0)

    async def get(self, keyword_id: UUID) -> Optional[SeoKeyword]:
        return (
            await self.db.execute(select(SeoKeyword).where(SeoKeyword.id == keyword_id))
        ).scalar_one_or_none()

    async def upsert(self, data: dict, *, actor: str = "admin") -> SeoKeyword:
        keyword_text = data["keyword"]
        normalized = normalize_keyword(keyword_text)
        existing = (
            await self.db.execute(
                select(SeoKeyword).where(SeoKeyword.keyword_normalized == normalized)
            )
        ).scalar_one_or_none()

        if existing:
            for k, v in data.items():
                if v is not None:
                    setattr(existing, k, v)
            existing.keyword_normalized = normalized
            if "frequency_exact" in data:
                existing.frequency_band = frequency_band(data.get("frequency_exact"))
            await self.db.flush()
            return existing

        row = SeoKeyword(
            **data,
            keyword_normalized=normalized,
        )
        if row.frequency_band is None:
            row.frequency_band = frequency_band(row.frequency_exact)
        self.db.add(row)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor,
            action="keyword.created",
            entity_type="seo_keyword",
            entity_id=row.id,
            new_value={"keyword": keyword_text},
        )
        return row

    async def bulk_import(self, items: list[dict], *, actor: str = "admin") -> int:
        added = 0
        for item in items:
            try:
                await self.upsert(item, actor=actor)
                added += 1
            except Exception:
                continue
        return added

    async def delete(self, keyword_id: UUID, *, actor: str) -> bool:
        row = await self.get(keyword_id)
        if not row:
            return False
        await self.db.delete(row)
        await self.db.flush()
        await AuditService(self.db).log(
            actor=actor, action="keyword.deleted", entity_type="seo_keyword", entity_id=keyword_id
        )
        return True

    # ── Clusters ───────────────────────────────────────────────────────
    async def list_clusters(self) -> list[SeoKeywordCluster]:
        return list(
            (
                await self.db.execute(
                    select(SeoKeywordCluster).order_by(
                        desc(SeoKeywordCluster.priority), SeoKeywordCluster.name
                    )
                )
            )
            .scalars()
            .all()
        )

    async def get_cluster(self, cluster_id: UUID) -> Optional[SeoKeywordCluster]:
        return (
            await self.db.execute(
                select(SeoKeywordCluster).where(SeoKeywordCluster.id == cluster_id)
            )
        ).scalar_one_or_none()

    async def upsert_cluster(self, data: dict, cluster_id: Optional[UUID] = None) -> SeoKeywordCluster:
        if cluster_id:
            row = await self.get_cluster(cluster_id)
            if row:
                for k, v in data.items():
                    setattr(row, k, v)
                await self.db.flush()
                return row
        row = SeoKeywordCluster(**data)
        self.db.add(row)
        await self.db.flush()
        return row

    async def auto_cluster(self) -> int:
        """Naive auto-cluster by shared root word among unclustered keywords.

        Returns number of new clusters created. Real clustering would call
        an external service; this is a placeholder that groups by first
        meaningful token so admins have something to inspect.
        """
        unclustered = list(
            (
                await self.db.execute(
                    select(SeoKeyword).where(SeoKeyword.cluster_id.is_(None))
                )
            )
            .scalars()
            .all()
        )
        groups: dict[str, list[SeoKeyword]] = defaultdict(list)
        for kw in unclustered:
            tokens = kw.keyword_normalized.split()
            if not tokens:
                continue
            # strip very common stopword "купить" etc; use longest stem
            anchor = max(tokens, key=len)
            groups[anchor].append(kw)

        created = 0
        for anchor, keywords in groups.items():
            if len(keywords) < 2:
                continue
            cluster = SeoKeywordCluster(
                name=anchor,
                slug=anchor,
                primary_keyword=max(
                    keywords, key=lambda k: k.frequency_exact or 0
                ).keyword,
                total_frequency=sum(k.frequency_exact or 0 for k in keywords),
                keyword_count=len(keywords),
                status="auto",
            )
            self.db.add(cluster)
            await self.db.flush()
            for kw in keywords:
                kw.cluster_id = cluster.id
            await self.db.flush()
            created += 1
        return created

    # ── Page-keyword mapping ───────────────────────────────────────────
    async def assign_to_page(
        self, *, page_id: UUID, keyword_id: UUID, is_primary: bool = False
    ) -> SeoPageKeyword:
        existing = (
            await self.db.execute(
                select(SeoPageKeyword).where(
                    SeoPageKeyword.page_id == page_id,
                    SeoPageKeyword.keyword_id == keyword_id,
                )
            )
        ).scalar_one_or_none()
        if existing:
            existing.is_primary = is_primary
            await self.db.flush()
            return existing
        row = SeoPageKeyword(page_id=page_id, keyword_id=keyword_id, is_primary=is_primary)
        self.db.add(row)
        await self.db.flush()
        return row
