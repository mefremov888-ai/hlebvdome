from __future__ import annotations
import enum, uuid
from sqlalchemy import Boolean, Column, DateTime, Enum, Float, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship
from app.models.models import Base, TimestampMixin, SoftDeleteMixin

class OrderStatus(str, enum.Enum):
    CART="cart"; PENDING="pending"; CONFIRMED="confirmed"
    PREPARING="preparing"; READY="ready"; PICKED_UP="picked_up"; CANCELLED="cancelled"

class PaymentStatus(str, enum.Enum):
    NONE="none"; PENDING="pending"; PAID="paid"; REFUNDED="refunded"; FAILED="failed"

class PickupLocation(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "pickup_locations"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(256), nullable=False)
    address = Column(String(512), nullable=False)
    short_address = Column(String(256), nullable=True)
    phone = Column(String(64), nullable=True)
    email = Column(String(256), nullable=True)
    working_hours = Column(JSONB, nullable=False, default=dict)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    image_url = Column(String(1024), nullable=True)
    description = Column(Text, nullable=True)
    features = Column(JSONB, nullable=False, default=list)
    orders = relationship("Order", back_populates="pickup_location")

class Order(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "orders"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_number = Column(String(32), unique=True, nullable=False, index=True)
    status = Column(Enum(OrderStatus), default=OrderStatus.CART, nullable=False, index=True)
    customer_name = Column(String(256), nullable=True)
    customer_phone = Column(String(64), nullable=True)
    customer_email = Column(String(256), nullable=True)
    customer_comment = Column(Text, nullable=True)
    pickup_location_id = Column(UUID(as_uuid=True), ForeignKey("pickup_locations.id"), nullable=True, index=True)
    pickup_date = Column(DateTime(timezone=True), nullable=True)
    pickup_location = relationship("PickupLocation", back_populates="orders")
    items = Column(JSONB, nullable=False, default=list)
    items_count = Column(Integer, default=0)
    subtotal = Column(Float, default=0)
    discount = Column(Float, default=0)
    total = Column(Float, default=0)
    currency = Column(String(3), default="RUB")
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.NONE)
    payment_method = Column(String(32), nullable=True)
    payment_id = Column(String(256), nullable=True)
    paid_at = Column(DateTime(timezone=True), nullable=True)
    utm_source = Column(String(256), nullable=True)
    utm_medium = Column(String(256), nullable=True)
    utm_campaign = Column(String(256), nullable=True)
    session_id = Column(String(256), nullable=True)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True)
    external_ids = Column(JSONB, nullable=False, default=dict)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    ready_at = Column(DateTime(timezone=True), nullable=True)
    picked_up_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancel_reason = Column(Text, nullable=True)
