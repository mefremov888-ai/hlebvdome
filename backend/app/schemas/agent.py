"""Pydantic schemas for AI agent endpoints."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.models import AgentRole


class AgentRunRequest(BaseModel):
    agent: AgentRole
    target_type: str = Field(..., description="recipe | blog_article | seo_meta | landing_section")
    target_id: Optional[UUID] = None
    task: str
    context: dict[str, Any] = Field(default_factory=dict)


class AgentActionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    agent_role: AgentRole
    target_type: str
    target_id: Optional[UUID] = None
    task: str
    status: str
    plan: Optional[dict[str, Any]] = None
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    context: Optional[dict[str, Any]] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_at: datetime


class AgentActionListOut(BaseModel):
    items: list[AgentActionOut]
    total: int
