"""Pydantic schemas for content (recipes, blog, seasonal, FAQ)."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# ── Recipe ────────────────────────────────────────────────────────────
class RecipeBase(BaseModel):
    slug: str = Field(..., min_length=1, max_length=512)
    title: str = Field(..., min_length=1, max_length=512)
    description: Optional[str] = None
    featured_image_url: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    total_time_minutes: Optional[int] = None
    difficulty: str = "easy"
    servings: int = 4
    ingredients: list[Any] = Field(default_factory=list)
    steps: list[Any] = Field(default_factory=list)
    nutrition: dict[str, Any] = Field(default_factory=dict)
    tips: Optional[str] = None
    related_product_ids: list[Any] = Field(default_factory=list)
    seo_keywords: list[Any] = Field(default_factory=list)
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    status: str = "draft"
    generated_by: str = "human"
    ai_prompt_used: Optional[str] = None


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    slug: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    featured_image_url: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    total_time_minutes: Optional[int] = None
    difficulty: Optional[str] = None
    servings: Optional[int] = None
    ingredients: Optional[list[Any]] = None
    steps: Optional[list[Any]] = None
    nutrition: Optional[dict[str, Any]] = None
    tips: Optional[str] = None
    related_product_ids: Optional[list[Any]] = None
    seo_keywords: Optional[list[Any]] = None
    seo_meta: Optional[dict[str, Any]] = None
    status: Optional[str] = None


class RecipeOut(RecipeBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class RecipeListOut(BaseModel):
    items: list[RecipeOut]
    total: int


# ── Blog ──────────────────────────────────────────────────────────────
class BlogBase(BaseModel):
    slug: str = Field(..., min_length=1, max_length=512)
    title: str = Field(..., min_length=1, max_length=512)
    description: Optional[str] = None
    content: str = ""
    excerpt: Optional[str] = None
    category: str = "general"
    tags: list[Any] = Field(default_factory=list)
    featured_image_url: Optional[str] = None
    related_product_ids: list[Any] = Field(default_factory=list)
    related_recipe_ids: list[Any] = Field(default_factory=list)
    seo_keywords: list[Any] = Field(default_factory=list)
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    read_time_minutes: int = 5
    status: str = "draft"
    generated_by: str = "human"
    ai_prompt_used: Optional[str] = None


class BlogCreate(BlogBase):
    pass


class BlogUpdate(BaseModel):
    slug: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[list[Any]] = None
    featured_image_url: Optional[str] = None
    related_product_ids: Optional[list[Any]] = None
    related_recipe_ids: Optional[list[Any]] = None
    seo_keywords: Optional[list[Any]] = None
    seo_meta: Optional[dict[str, Any]] = None
    read_time_minutes: Optional[int] = None
    status: Optional[str] = None


class BlogOut(BlogBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class BlogListOut(BaseModel):
    items: list[BlogOut]
    total: int


# ── Seasonal ──────────────────────────────────────────────────────────
class SeasonalBase(BaseModel):
    slug: str = Field(..., min_length=1, max_length=512)
    title: str = Field(..., min_length=1, max_length=512)
    description: Optional[str] = None
    content: str = ""
    season: str
    active_from: Optional[datetime] = None
    active_until: Optional[datetime] = None
    featured_image_url: Optional[str] = None
    related_product_ids: list[Any] = Field(default_factory=list)
    cta_text: Optional[str] = None
    cta_url: Optional[str] = None
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    status: str = "draft"


class SeasonalCreate(SeasonalBase):
    pass


class SeasonalUpdate(BaseModel):
    slug: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    season: Optional[str] = None
    active_from: Optional[datetime] = None
    active_until: Optional[datetime] = None
    featured_image_url: Optional[str] = None
    related_product_ids: Optional[list[Any]] = None
    cta_text: Optional[str] = None
    cta_url: Optional[str] = None
    seo_meta: Optional[dict[str, Any]] = None
    status: Optional[str] = None


class SeasonalOut(SeasonalBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class SeasonalListOut(BaseModel):
    items: list[SeasonalOut]


# ── FAQ ───────────────────────────────────────────────────────────────
class FaqBase(BaseModel):
    question: str
    answer: str
    category: str = "general"
    sort_order: int = 0
    is_active: bool = True


class FaqCreate(FaqBase):
    pass


class FaqOut(FaqBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID


class FaqListOut(BaseModel):
    items: list[FaqOut]
