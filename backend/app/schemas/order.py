"""Pydantic schemas for orders, cart, locations."""
from __future__ import annotations
from typing import Any, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.order_models import OrderStatus, PaymentStatus


# ── Pickup locations ───────────────────────────────────────────────────
class PickupLocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    address: str
    short_address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    working_hours: dict[str, Any] = Field(default_factory=dict)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    image_url: Optional[str] = None
    description: Optional[str] = None
    features: list[Any] = Field(default_factory=list)
    sort_order: int = 0


class PickupLocationListOut(BaseModel):
    items: list[PickupLocationOut]


# ── Cart / order items ─────────────────────────────────────────────────
class CartItem(BaseModel):
    product_id: UUID
    product_name: str
    quantity: int
    price: float
    total: float
    image_url: Optional[str] = None
    slug: Optional[str] = None


class AddItemRequest(BaseModel):
    product_id: UUID
    quantity: int = Field(1, ge=1, le=100)


class UpdateItemRequest(BaseModel):
    quantity: int = Field(..., ge=0, le=100)


# ── Checkout ───────────────────────────────────────────────────────────
class CheckoutRequest(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=256)
    customer_phone: str = Field(..., min_length=4, max_length=64)
    customer_email: Optional[str] = Field(None, max_length=256)
    comment: Optional[str] = None
    pickup_location_id: Optional[UUID] = None
    pickup_date: Optional[datetime] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    session_id: Optional[str] = None


# ── Admin ──────────────────────────────────────────────────────────────
class UpdateStatusRequest(BaseModel):
    status: OrderStatus
    cancel_reason: Optional[str] = None


# ── Order responses ────────────────────────────────────────────────────
class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    order_number: str
    status: OrderStatus
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    customer_comment: Optional[str] = None
    pickup_location_id: Optional[UUID] = None
    pickup_date: Optional[datetime] = None
    items: list[dict[str, Any]] = Field(default_factory=list)
    items_count: int = 0
    subtotal: float = 0
    discount: float = 0
    total: float = 0
    currency: str = "RUB"
    payment_status: PaymentStatus = PaymentStatus.NONE
    payment_method: Optional[str] = None
    confirmed_at: Optional[datetime] = None
    ready_at: Optional[datetime] = None
    picked_up_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancel_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class OrderListOut(BaseModel):
    items: list[OrderOut]
    total: int


class OrderTrackOut(BaseModel):
    """Public track response — drops sensitive customer data."""
    model_config = ConfigDict(from_attributes=True)
    order_number: str
    status: OrderStatus
    total: float
    items_count: int
    created_at: datetime
    confirmed_at: Optional[datetime] = None
    ready_at: Optional[datetime] = None
    picked_up_at: Optional[datetime] = None
    customer_name: Optional[str] = None
