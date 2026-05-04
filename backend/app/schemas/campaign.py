"""Pydantic schemas for campaigns + tracking + uploads."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CampaignBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    slug: str = Field(..., min_length=1, max_length=256)
    description: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    landing_page_id: Optional[UUID] = None
    status: str = "draft"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignCreate(CampaignBase):
    pass


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    landing_page_id: Optional[UUID] = None
    status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignOut(CampaignBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    metrics: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class CampaignListOut(BaseModel):
    items: list[CampaignOut]
    total: int


class CampaignMetricsOut(BaseModel):
    leads: int = 0
    orders: int = 0
    revenue: float = 0


# ── Tracking ──────────────────────────────────────────────────────────
class TrackingEventIn(BaseModel):
    event_name: str = Field(..., min_length=1, max_length=128)
    page_id: Optional[UUID] = None
    session_id: Optional[str] = Field(None, max_length=256)
    payload: dict[str, Any] = Field(default_factory=dict)


class TrackingEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    event_name: str
    page_id: Optional[UUID] = None
    session_id: Optional[str] = None
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class TrackingEventListOut(BaseModel):
    items: list[TrackingEventOut]
    total: int


class TrackingSummaryOut(BaseModel):
    since_hours: int
    counts: dict[str, int]


# ── Uploads ───────────────────────────────────────────────────────────
class UploadOut(BaseModel):
    url: str
    filename: str
    size_bytes: int
    content_type: str
