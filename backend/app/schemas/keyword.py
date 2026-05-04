"""Pydantic schemas for SEO keywords + clusters."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.seo_models import KeywordFrequency, KeywordIntent


class KeywordBase(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=512)
    frequency_exact: Optional[int] = None
    frequency_broad: Optional[int] = None
    frequency_band: Optional[KeywordFrequency] = None
    intent: Optional[KeywordIntent] = None
    is_geo: bool = False
    geo_region: Optional[str] = None
    cluster_id: Optional[UUID] = None
    source: str = "manual"
    tags: list[Any] = Field(default_factory=list)


class KeywordCreate(KeywordBase):
    pass


class KeywordUpdate(BaseModel):
    keyword: Optional[str] = None
    frequency_exact: Optional[int] = None
    frequency_broad: Optional[int] = None
    frequency_band: Optional[KeywordFrequency] = None
    intent: Optional[KeywordIntent] = None
    is_geo: Optional[bool] = None
    geo_region: Optional[str] = None
    cluster_id: Optional[UUID] = None
    tags: Optional[list[Any]] = None


class KeywordOut(KeywordBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    keyword_normalized: str
    last_checked_at: Optional[datetime] = None
    created_at: datetime


class KeywordListOut(BaseModel):
    items: list[KeywordOut]
    total: int


class KeywordBulkImport(BaseModel):
    items: list[KeywordCreate]


class ClusterBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    slug: str = Field(..., min_length=1, max_length=256)
    primary_keyword: Optional[str] = None
    target_page_id: Optional[UUID] = None
    content_brief: dict[str, Any] = Field(default_factory=dict)
    priority: int = 0
    status: str = "new"


class ClusterOut(ClusterBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    total_frequency: int = 0
    keyword_count: int = 0


class ClusterListOut(BaseModel):
    items: list[ClusterOut]


class PageKeywordAssign(BaseModel):
    page_id: UUID
    keyword_id: UUID
    is_primary: bool = False
