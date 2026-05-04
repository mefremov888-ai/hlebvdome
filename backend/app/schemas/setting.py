"""Pydantic schemas for site settings."""
from __future__ import annotations
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SettingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    key: str
    value: Any
    category: str = "general"
    description: Optional[str] = None


class SettingListOut(BaseModel):
    items: list[SettingOut]


class SettingUpsert(BaseModel):
    value: Any
    category: str = "general"
    description: Optional[str] = None


class PublicSettingsOut(BaseModel):
    settings: dict[str, Any] = Field(default_factory=dict)
