"""Pydantic schemas for SEO audit + redirects + sitemap."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RedirectBase(BaseModel):
    source_path: str = Field(..., min_length=1, max_length=1024)
    target_path: str = Field(..., min_length=1, max_length=1024)
    status_code: int = Field(301, ge=300, le=399)
    is_active: bool = True


class RedirectCreate(RedirectBase):
    pass


class RedirectOut(RedirectBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


class RedirectListOut(BaseModel):
    items: list[RedirectOut]


class RedirectLookupResponse(BaseModel):
    target: str
    status_code: int


class AuditResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    page_id: Optional[UUID] = None
    audit_type: str
    score: Optional[float] = None
    results: dict[str, Any] = Field(default_factory=dict)
    recommendations: list[Any] = Field(default_factory=list)
    created_at: datetime


class SitemapEntry(BaseModel):
    slug: str
    updated_at: Optional[str] = None


class SitemapDataOut(BaseModel):
    pages: list[SitemapEntry] = Field(default_factory=list)
    products: list[SitemapEntry] = Field(default_factory=list)
    recipes: list[SitemapEntry] = Field(default_factory=list)
    articles: list[SitemapEntry] = Field(default_factory=list)


class SchemaOrgRequest(BaseModel):
    page_type: str = Field(..., description="homepage|product|recipe|article|faq")
    slug: Optional[str] = None
    extra: dict[str, Any] = Field(default_factory=dict)


class SchemaOrgResponse(BaseModel):
    schemas: list[dict[str, Any]]
