"""Pydantic schemas for leads & form submissions."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.models import LeadStatus


class LeadSubmitRequest(BaseModel):
    form_slug: Optional[str] = None
    name: Optional[str] = Field(None, max_length=256)
    phone: Optional[str] = Field(None, max_length=64)
    email: Optional[str] = Field(None, max_length=256)
    message: Optional[str] = Field(None, max_length=5000)
    form_data: dict[str, Any] = Field(default_factory=dict)
    source: Optional[str] = Field(None, max_length=256)
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    utm_term: Optional[str] = None
    utm_content: Optional[str] = None
    referrer: Optional[str] = Field(None, max_length=1024)
    landing_page: Optional[str] = Field(None, max_length=1024)
    consent: bool = Field(True, description="152-FZ consent checkbox")


class LeadStatusUpdate(BaseModel):
    status: LeadStatus


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    message: Optional[str] = None
    status: LeadStatus
    form_id: Optional[UUID] = None
    form_data: dict[str, Any] = Field(default_factory=dict)
    source: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    utm_term: Optional[str] = None
    utm_content: Optional[str] = None
    referrer: Optional[str] = None
    landing_page: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class LeadListOut(BaseModel):
    items: list[LeadOut]
    total: int


class FormDefinitionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    slug: str
    fields: list[Any] = Field(default_factory=list)
    success_message: Optional[str] = None
    is_active: bool = True


class FormDefinitionListOut(BaseModel):
    items: list[FormDefinitionOut]
