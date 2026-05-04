"""Pydantic schemas for pages, sections, page versions, public render."""
from __future__ import annotations
from typing import Any, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.models import PageStatus, SectionType


# ── Sections ───────────────────────────────────────────────────────────
class SectionBase(BaseModel):
    type: SectionType
    sort_order: int = 0
    props: dict[str, Any] = Field(default_factory=dict)
    styling: dict[str, Any] = Field(default_factory=dict)
    responsive: dict[str, Any] = Field(default_factory=dict)
    display_conditions: dict[str, Any] = Field(default_factory=dict)
    visible: bool = True


class SectionCreate(SectionBase):
    pass


class SectionUpdate(BaseModel):
    type: Optional[SectionType] = None
    sort_order: Optional[int] = None
    props: Optional[dict[str, Any]] = None
    styling: Optional[dict[str, Any]] = None
    responsive: Optional[dict[str, Any]] = None
    display_conditions: Optional[dict[str, Any]] = None
    visible: Optional[bool] = None


class SectionOut(SectionBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    page_id: UUID
    created_at: datetime
    updated_at: datetime


class SectionReorderItem(BaseModel):
    id: UUID
    sort_order: int


class SectionReorderRequest(BaseModel):
    items: list[SectionReorderItem]


# ── Pages ──────────────────────────────────────────────────────────────
class PageBase(BaseModel):
    slug: str = Field(..., min_length=1, max_length=512)
    title: str = Field(..., min_length=1, max_length=512)
    description: Optional[str] = None
    status: PageStatus = PageStatus.DRAFT
    layout_config: dict[str, Any] = Field(default_factory=dict)
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    campaign_config: dict[str, Any] = Field(default_factory=dict)
    design_tokens: dict[str, Any] = Field(default_factory=dict)
    tracking_config: dict[str, Any] = Field(default_factory=dict)


class PageCreate(PageBase):
    pass


class PageUpdate(BaseModel):
    slug: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[PageStatus] = None
    layout_config: Optional[dict[str, Any]] = None
    seo_meta: Optional[dict[str, Any]] = None
    campaign_config: Optional[dict[str, Any]] = None
    design_tokens: Optional[dict[str, Any]] = None
    tracking_config: Optional[dict[str, Any]] = None
    change_description: Optional[str] = None


class PageOut(PageBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    version: int
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class PageDetailOut(PageOut):
    sections: list[SectionOut] = Field(default_factory=list)


class PageListOut(BaseModel):
    items: list[PageOut]
    total: int


class PageRenderOut(BaseModel):
    """Lighter page payload for public render: drops admin-only fields."""
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    slug: str
    title: str
    description: Optional[str] = None
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    layout_config: dict[str, Any] = Field(default_factory=dict)
    design_tokens: dict[str, Any] = Field(default_factory=dict)
    tracking_config: dict[str, Any] = Field(default_factory=dict)
    sections: list[SectionOut] = Field(default_factory=list)


# ── Versions ───────────────────────────────────────────────────────────
class PageVersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    page_id: UUID
    version: int
    snapshot: dict[str, Any]
    diff: Optional[dict[str, Any]] = None
    changed_by: Optional[str] = None
    change_type: Optional[str] = None
    change_description: Optional[str] = None
    created_at: datetime
