"""Pydantic schemas for products & categories."""
from __future__ import annotations
from typing import Any, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ProductCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    slug: str = Field(..., min_length=1, max_length=256)
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int = 0
    parent_id: Optional[UUID] = None


class ProductCategoryCreate(ProductCategoryBase):
    pass


class ProductCategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: Optional[int] = None
    parent_id: Optional[UUID] = None


class ProductCategoryOut(ProductCategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    updated_at: datetime


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=512)
    slug: str = Field(..., min_length=1, max_length=512)
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: float = 0.0
    old_price: Optional[float] = None
    currency: str = "RUB"
    in_stock: bool = True
    stock_quantity: Optional[int] = None
    images: list[dict[str, Any]] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)
    seo_meta: dict[str, Any] = Field(default_factory=dict)
    nutrition: dict[str, Any] = Field(default_factory=dict)
    category_id: Optional[UUID] = None
    is_featured: bool = False
    is_new: bool = False
    sort_order: int = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[float] = None
    old_price: Optional[float] = None
    currency: Optional[str] = None
    in_stock: Optional[bool] = None
    stock_quantity: Optional[int] = None
    images: Optional[list[dict[str, Any]]] = None
    attributes: Optional[dict[str, Any]] = None
    seo_meta: Optional[dict[str, Any]] = None
    nutrition: Optional[dict[str, Any]] = None
    category_id: Optional[UUID] = None
    is_featured: Optional[bool] = None
    is_new: Optional[bool] = None
    sort_order: Optional[int] = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    updated_at: datetime


class ProductListOut(BaseModel):
    items: list[ProductOut]
    total: int


class ProductCategoryListOut(BaseModel):
    items: list[ProductCategoryOut]
