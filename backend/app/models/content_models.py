"""Content models — AI-generated Recipes, Blog, Seasonal pages."""
from __future__ import annotations
import uuid
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from app.models.models import Base, TimestampMixin, SoftDeleteMixin

class Recipe(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "recipes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(512), unique=True, nullable=False, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text)
    featured_image_url = Column(String(1024))
    prep_time_minutes = Column(Integer)
    cook_time_minutes = Column(Integer)
    total_time_minutes = Column(Integer)
    difficulty = Column(String(32), default="easy")
    servings = Column(Integer, default=4)
    ingredients = Column(JSONB, nullable=False, default=list)
    steps = Column(JSONB, nullable=False, default=list)
    nutrition = Column(JSONB, nullable=False, default=dict)
    tips = Column(Text)
    related_product_ids = Column(JSONB, default=list)
    seo_keywords = Column(JSONB, default=list)
    seo_meta = Column(JSONB, default=dict)
    status = Column(String(32), default="draft", index=True)
    published_at = Column(DateTime(timezone=True))
    generated_by = Column(String(32), default="human")
    ai_prompt_used = Column(Text)

class BlogArticle(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "blog_articles"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(512), unique=True, nullable=False, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text)
    content = Column(Text, default="")
    excerpt = Column(Text)
    category = Column(String(64), default="general", index=True)
    tags = Column(JSONB, default=list)
    featured_image_url = Column(String(1024))
    related_product_ids = Column(JSONB, default=list)
    related_recipe_ids = Column(JSONB, default=list)
    seo_keywords = Column(JSONB, default=list)
    seo_meta = Column(JSONB, default=dict)
    read_time_minutes = Column(Integer, default=5)
    status = Column(String(32), default="draft", index=True)
    published_at = Column(DateTime(timezone=True))
    generated_by = Column(String(32), default="human")
    ai_prompt_used = Column(Text)

class SeasonalPage(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "seasonal_pages"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(512), unique=True, nullable=False, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text)
    content = Column(Text, default="")
    season = Column(String(64), nullable=False, index=True)
    active_from = Column(DateTime(timezone=True))
    active_until = Column(DateTime(timezone=True))
    featured_image_url = Column(String(1024))
    related_product_ids = Column(JSONB, default=list)
    cta_text = Column(String(256))
    cta_url = Column(String(512))
    seo_meta = Column(JSONB, default=dict)
    status = Column(String(32), default="draft", index=True)
    published_at = Column(DateTime(timezone=True))

class FaqItem(Base, TimestampMixin):
    __tablename__ = "faq_items"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(64), default="general")
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
