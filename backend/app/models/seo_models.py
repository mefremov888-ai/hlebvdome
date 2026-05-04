from __future__ import annotations
import enum, uuid
from sqlalchemy import Boolean, Column, DateTime, Enum, Float, ForeignKey, Index, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from app.models.models import Base, TimestampMixin

class KeywordIntent(str, enum.Enum):
    INFORMATIONAL="informational"; COMMERCIAL="commercial"; TRANSACTIONAL="transactional"; NAVIGATIONAL="navigational"
class KeywordFrequency(str, enum.Enum):
    HIGH="high"; MEDIUM="medium"; LOW="low"; MICRO="micro"

class SeoKeyword(Base, TimestampMixin):
    __tablename__ = "seo_keywords"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keyword = Column(String(512), nullable=False, unique=True, index=True)
    keyword_normalized = Column(String(512), nullable=False, index=True)
    frequency_exact = Column(Integer, nullable=True)
    frequency_broad = Column(Integer, nullable=True)
    frequency_band = Column(Enum(KeywordFrequency), nullable=True)
    intent = Column(Enum(KeywordIntent), nullable=True)
    is_geo = Column(Boolean, default=False)
    geo_region = Column(String(128), nullable=True)
    cluster_id = Column(UUID(as_uuid=True), ForeignKey("seo_keyword_clusters.id"), nullable=True, index=True)
    source = Column(String(64), default="manual")
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    tags = Column(JSONB, nullable=False, default=list)
    cluster = relationship("SeoKeywordCluster", back_populates="keywords")

class SeoKeywordCluster(Base, TimestampMixin):
    __tablename__ = "seo_keyword_clusters"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(256), nullable=False)
    slug = Column(String(256), nullable=False, index=True)
    primary_keyword = Column(String(512), nullable=True)
    total_frequency = Column(Integer, default=0)
    keyword_count = Column(Integer, default=0)
    target_page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    content_brief = Column(JSONB, nullable=False, default=dict)
    priority = Column(Integer, default=0)
    status = Column(String(32), default="new")
    keywords = relationship("SeoKeyword", back_populates="cluster")

class SeoPageKeyword(Base, TimestampMixin):
    __tablename__ = "seo_page_keywords"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=False, index=True)
    keyword_id = Column(UUID(as_uuid=True), ForeignKey("seo_keywords.id"), nullable=False, index=True)
    is_primary = Column(Boolean, default=False)
    in_title = Column(Boolean, default=False)
    in_h1 = Column(Boolean, default=False)
    in_description = Column(Boolean, default=False)
    in_content = Column(Boolean, default=False)

class SeoPositionCheck(Base, TimestampMixin):
    __tablename__ = "seo_position_checks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keyword_id = Column(UUID(as_uuid=True), ForeignKey("seo_keywords.id"), nullable=False, index=True)
    position_yandex = Column(Integer, nullable=True)
    position_google = Column(Integer, nullable=True)
    url_found = Column(String(1024), nullable=True)
    search_region = Column(String(128), default="Москва")
    check_date = Column(DateTime(timezone=True), server_default=func.now())
