"""Orders API — public cart/checkout/track + admin order management."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.models.order_models import OrderStatus
from app.schemas.order import (
    AddItemRequest,
    CheckoutRequest,
    OrderListOut,
    OrderOut,
    OrderTrackOut,
    PickupLocationListOut,
    PickupLocationOut,
    UpdateItemRequest,
    UpdateStatusRequest,
)
from app.services.order_service import OrderService

router = APIRouter()


# ── Public: locations ──────────────────────────────────────────────────
@router.get("/locations", response_model=PickupLocationListOut)
async def list_pickup_locations(db: AsyncSession = Depends(get_db)):
    locations = await OrderService(db).list_locations()
    return PickupLocationListOut(
        items=[PickupLocationOut.model_validate(loc) for loc in locations]
    )


# ── Public: cart ───────────────────────────────────────────────────────
@router.post("/cart", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def create_cart(request: Request, db: AsyncSession = Depends(get_db)):
    session_id = request.headers.get("X-Session-Id")
    cart = await OrderService(db).create_cart(session_id=session_id)
    return OrderOut.model_validate(cart)


@router.get("/cart/{cart_id}", response_model=OrderOut)
async def get_cart(cart_id: UUID, db: AsyncSession = Depends(get_db)):
    cart = await OrderService(db).get_cart(cart_id)
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cart not found"
        )
    return OrderOut.model_validate(cart)


@router.post("/cart/{cart_id}/items", response_model=OrderOut)
async def add_item(
    cart_id: UUID, payload: AddItemRequest, db: AsyncSession = Depends(get_db)
):
    try:
        cart = await OrderService(db).add_item(
            cart_id, payload.product_id, payload.quantity
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found or already submitted",
        )
    return OrderOut.model_validate(cart)


@router.patch("/cart/{cart_id}/items/{product_id}", response_model=OrderOut)
async def update_item(
    cart_id: UUID,
    product_id: UUID,
    payload: UpdateItemRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        cart = await OrderService(db).update_item(
            cart_id, product_id, payload.quantity
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found or already submitted",
        )
    return OrderOut.model_validate(cart)


@router.post("/cart/{cart_id}/checkout", response_model=OrderOut)
async def checkout(
    cart_id: UUID, payload: CheckoutRequest, db: AsyncSession = Depends(get_db)
):
    try:
        order = await OrderService(db).checkout(cart_id, payload.model_dump())
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found or already submitted",
        )
    return OrderOut.model_validate(order)


# ── Public: track ──────────────────────────────────────────────────────
@router.get("/track/{order_number}", response_model=OrderTrackOut)
async def track_order(order_number: str, db: AsyncSession = Depends(get_db)):
    order = await OrderService(db).get_by_number(order_number)
    if not order or order.status == OrderStatus.CART:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден"
        )
    return OrderTrackOut.model_validate(order)


# ── Admin ──────────────────────────────────────────────────────────────
@router.get("", response_model=OrderListOut)
async def list_orders(
    status_filter: Optional[OrderStatus] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    items, total = await OrderService(db).list_orders(
        status=status_filter, limit=limit, offset=offset
    )
    return OrderListOut(
        items=[OrderOut.model_validate(o) for o in items], total=total
    )


@router.get("/{order_id}", response_model=OrderOut)
async def get_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    order = await OrderService(db).get_by_id(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    return OrderOut.model_validate(order)


@router.patch("/{order_id}/status", response_model=OrderOut)
async def update_order_status(
    order_id: UUID,
    payload: UpdateStatusRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    try:
        order = await OrderService(db).update_status(
            order_id, payload.status, cancel_reason=payload.cancel_reason
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        ) from e
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    return OrderOut.model_validate(order)
