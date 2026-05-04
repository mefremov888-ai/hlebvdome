"""All core database models for the bakery platform."""
from __future__ import annotations
import enum, uuid
from datetime import datetime
from sqlalchemy import (Boolean, Column, DateTime, Enum, Float, ForeignKey, Index,
    Integer, String, Text, func)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class SoftDeleteMixin:
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

# ── Enums ──
class PageStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

class SectionType(str, enum.Enum):
    HERO = "hero"
    CTA = "cta"
    TEXT_BLOCK = "text_block"
    IMAGE_BLOCK = "image_block"
    PRODUCT_GRID = "product_grid"
    TESTIMONIALS = "testimonials"
    FAQ = "faq"
    HEADER = "header"
    FOOTER = "footer"
    FORM = "form"

class AgentRole(str, enum.Enum):
    CONTENT = "content"
    SEO = "seo"
    CRO = "cro"
    DESIGN = "design"

class LeadStatus(str, enum.Enum):
    RECEIVED = "received"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    REJECTED = "rejected"

# ── Pages & Sections ──
class Page(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "pages"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(512), unique=True, nullable=False, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(PageStatus), default=PageStatus.DRAFT, nullable=False, index=True)
    version = Column(Integer, default=1)
    layout_config = Column(JSONB, nullable=False, default=dict)
    seo_meta = Column(JSONB, nullable=False, default=dict)
    campaign_config = Column(JSONB, nullable=False, default=dict)
    design_tokens = Column(JSONB, nullable=False, default=dict)
    tracking_config = Column(JSONB, nullable=False, default=dict)
    published_at = Column(DateTime(timezone=True), nullable=True)
    cloned_from_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    sections = relationship("Section", back_populates="page", order_by="Section.sort_order")

class Section(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "sections"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=False, index=True)
    type = Column(Enum(SectionType), nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    props = Column(JSONB, nullable=False, default=dict)
    styling = Column(JSONB, nullable=False, default=dict)
    responsive = Column(JSONB, nullable=False, default=dict)
    display_conditions = Column(JSONB, nullable=False, default=dict)
    visible = Column(Boolean, default=True, nullable=False)
    page = relationship("Page", back_populates="sections")

class PageVersion(Base, TimestampMixin):
    __tablename__ = "page_versions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=False, index=True)
    version = Column(Integer, nullable=False)
    snapshot = Column(JSONB, nullable=False)
    diff = Column(JSONB, nullable=True)
    changed_by = Column(String(256), nullable=True)
    change_type = Column(String(64), nullable=True)
    change_description = Column(Text, nullable=True)

# ── Products ──
class ProductCategory(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "product_categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(256), nullable=False)
    slug = Column(String(256), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    image_url = Column(String(1024), nullable=True)
    sort_order = Column(Integer, default=0)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("product_categories.id"), nullable=True)
    products = relationship("Product", back_populates="category")

class Product(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "products"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(512), nullable=False)
    slug = Column(String(512), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    short_description = Column(String(1024), nullable=True)
    price = Column(Float, default=0, nullable=False)
    old_price = Column(Float, nullable=True)
    currency = Column(String(3), default="RUB")
    in_stock = Column(Boolean, default=True)
    stock_quantity = Column(Integer, nullable=True)
    images = Column(JSONB, nullable=False, default=list)
    attributes = Column(JSONB, nullable=False, default=dict)
    seo_meta = Column(JSONB, nullable=False, default=dict)
    category_id = Column(UUID(as_uuid=True), ForeignKey("product_categories.id"), nullable=True, index=True)
    nutrition = Column(JSONB, nullable=False, default=dict)
    external_ids = Column(JSONB, nullable=False, default=dict)
    is_featured = Column(Boolean, default=False)
    is_new = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    category = relationship("ProductCategory", back_populates="products")

# ── AI Agents ──
class AgentAction(Base, TimestampMixin):
    __tablename__ = "agent_actions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_role = Column(Enum(AgentRole), nullable=False)
    target_type = Column(String(64), nullable=False)
    target_id = Column(UUID(as_uuid=True), nullable=True)
    task = Column(Text, nullable=False)
    status = Column(String(32), default="pending", nullable=False, index=True)
    plan = Column(JSONB, nullable=True)
    result = Column(JSONB, nullable=True)
    error = Column(Text, nullable=True)
    context = Column(JSONB, nullable=True)
    approved_by = Column(String(256), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)

# ── Campaigns & Leads ──
class Campaign(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "campaigns"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(256), nullable=False)
    slug = Column(String(256), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    utm_source = Column(String(256), nullable=True)
    utm_medium = Column(String(256), nullable=True)
    utm_campaign = Column(String(256), nullable=True)
    landing_page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    status = Column(String(32), default="draft")
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    metrics = Column(JSONB, nullable=False, default=dict)

class FormDefinition(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "form_definitions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(256), nullable=False)
    slug = Column(String(256), unique=True, nullable=False)
    fields = Column(JSONB, nullable=False, default=list)
    notification_config = Column(JSONB, nullable=False, default=dict)
    success_message = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)

class Lead(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "leads"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    form_id = Column(UUID(as_uuid=True), ForeignKey("form_definitions.id"), nullable=True)
    name = Column(String(256), nullable=True)
    phone = Column(String(64), nullable=True)
    email = Column(String(256), nullable=True)
    message = Column(Text, nullable=True)
    status = Column(Enum(LeadStatus), default=LeadStatus.RECEIVED, nullable=False, index=True)
    form_data = Column(JSONB, nullable=False, default=dict)
    source = Column(String(256), nullable=True)
    utm_source = Column(String(256), nullable=True)
    utm_medium = Column(String(256), nullable=True)
    utm_campaign = Column(String(256), nullable=True)
    utm_term = Column(String(256), nullable=True)
    utm_content = Column(String(256), nullable=True)
    referrer = Column(String(1024), nullable=True)
    landing_page = Column(String(1024), nullable=True)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=True)

# ── SEO ──
class Redirect(Base, TimestampMixin):
    __tablename__ = "redirects"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_path = Column(String(1024), unique=True, nullable=False, index=True)
    target_path = Column(String(1024), nullable=False)
    status_code = Column(Integer, default=301)
    is_active = Column(Boolean, default=True)

class SeoAuditResult(Base, TimestampMixin):
    __tablename__ = "seo_audit_results"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    audit_type = Column(String(64), nullable=False)
    score = Column(Float, nullable=True)
    results = Column(JSONB, nullable=False)
    recommendations = Column(JSONB, nullable=False, default=list)

# ── Tracking & Audit ──
class TrackingEvent(Base, TimestampMixin):
    __tablename__ = "tracking_events"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_name = Column(String(128), nullable=False, index=True)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    session_id = Column(String(256), nullable=True, index=True)
    payload = Column(JSONB, nullable=False, default=dict)
    ip_hash = Column(String(64), nullable=True)
    user_agent = Column(String(512), nullable=True)

class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_log"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor = Column(String(256), nullable=False)
    action = Column(String(64), nullable=False, index=True)
    entity_type = Column(String(64), nullable=False, index=True)
    entity_id = Column(UUID(as_uuid=True), nullable=True)
    old_value = Column(JSONB, nullable=True)
    new_value = Column(JSONB, nullable=True)
    # `metadata` is reserved on SQLAlchemy DeclarativeBase — use audit_metadata
    audit_metadata = Column("metadata", JSONB, nullable=True)

# ── Integration & Config ──
class IntegrationConfig(Base, TimestampMixin):
    __tablename__ = "integration_configs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider = Column(String(64), unique=True, nullable=False)
    name = Column(String(256), nullable=False)
    is_active = Column(Boolean, default=False)
    connection_config = Column(JSONB, nullable=False, default=dict)
    field_mappings = Column(JSONB, nullable=False, default=dict)
    sync_config = Column(JSONB, nullable=False, default=dict)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)

class IntegrationSyncLog(Base, TimestampMixin):
    __tablename__ = "integration_sync_logs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    integration_id = Column(UUID(as_uuid=True), ForeignKey("integration_configs.id"), nullable=False)
    entity_type = Column(String(64), nullable=False)
    direction = Column(String(16), nullable=False)
    status = Column(String(32), nullable=False)
    total_records = Column(Integer, default=0)
    processed_records = Column(Integer, default=0)
    failed_records = Column(Integer, default=0)
    errors = Column(JSONB, nullable=False, default=list)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

class DesignToken(Base, TimestampMixin):
    __tablename__ = "design_tokens"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(128), unique=True, nullable=False)
    category = Column(String(64), nullable=False)
    value = Column(JSONB, nullable=False)
    description = Column(Text, nullable=True)

class SiteSetting(Base, TimestampMixin):
    __tablename__ = "site_settings"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String(128), unique=True, nullable=False, index=True)
    value = Column(JSONB, nullable=False)
    category = Column(String(64), default="general")
    description = Column(Text, nullable=True)

class ComponentDefinition(Base, TimestampMixin):
    __tablename__ = "component_definitions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(128), unique=True, nullable=False)
    label = Column(String(256), nullable=False)
    category = Column(String(64), nullable=False)
    props_schema = Column(JSONB, nullable=False)
    default_props = Column(JSONB, nullable=False, default=dict)
    description = Column(Text, nullable=True)
    icon = Column(String(64), nullable=True)

class SchemaDefinition(Base, TimestampMixin):
    __tablename__ = "schema_definitions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type = Column(String(128), nullable=False, index=True)
    name = Column(String(256), nullable=False)
    version = Column(Integer, default=1, nullable=False)
    schema = Column(JSONB, nullable=False)
    migration = Column(JSONB, nullable=True)
    is_active = Column(Boolean, default=True)

class SystemSnapshot(Base, TimestampMixin):
    __tablename__ = "system_snapshots"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_type = Column(String(64), nullable=False)
    data = Column(JSONB, nullable=False)
    created_by = Column(String(256), nullable=True)
