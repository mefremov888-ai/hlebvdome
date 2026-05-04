"""Order Service — cart, checkout, tracking, admin status transitions."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from app.models.models import Product
from app.models.order_models import (
    Order,
    OrderStatus,
    PickupLocation,
)


# Valid status transitions (admin only — except CART→PENDING via checkout)
_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.CART: {OrderStatus.PENDING, OrderStatus.CANCELLED},
    OrderStatus.PENDING: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.PICKED_UP, OrderStatus.CANCELLED},
    OrderStatus.PICKED_UP: set(),
    OrderStatus.CANCELLED: set(),
}


class OrderService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Pickup locations ───────────────────────────────────────────────
    async def list_locations(self) -> list[PickupLocation]:
        stmt = (
            select(PickupLocation)
            .where(
                PickupLocation.is_deleted.is_(False),
                PickupLocation.is_active.is_(True),
            )
            .order_by(PickupLocation.sort_order, PickupLocation.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    # ── Cart ───────────────────────────────────────────────────────────
    async def _generate_order_number(self) -> str:
        today = datetime.now(timezone.utc).strftime("%Y%m%d")
        prefix = f"ORD-{today}-"
        stmt = select(func.count(Order.id)).where(
            Order.order_number.like(f"{prefix}%")
        )
        count = (await self.db.execute(stmt)).scalar_one() or 0
        return f"{prefix}{count + 1:03d}"

    async def create_cart(self, *, session_id: Optional[str] = None) -> Order:
        order = Order(
            order_number=await self._generate_order_number(),
            status=OrderStatus.CART,
            items=[],
            items_count=0,
            subtotal=0,
            total=0,
            session_id=session_id,
        )
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def get_cart(self, cart_id: UUID) -> Optional[Order]:
        """Returns order regardless of status — caller decides what to do."""
        stmt = select(Order).where(
            Order.id == cart_id, Order.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_active_cart(self, cart_id: UUID) -> Optional[Order]:
        """Cart that can still be modified (status=CART)."""
        order = await self.get_cart(cart_id)
        if order and order.status == OrderStatus.CART:
            return order
        return None

    async def get_by_number(self, order_number: str) -> Optional[Order]:
        stmt = select(Order).where(
            Order.order_number == order_number, Order.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    def _recalculate_totals(self, order: Order) -> None:
        items = order.items or []
        order.items_count = sum(int(it.get("quantity", 0)) for it in items)
        order.subtotal = float(sum(float(it.get("total", 0)) for it in items))
        order.total = order.subtotal - float(order.discount or 0)

    async def _build_cart_item(self, product_id: UUID, quantity: int) -> dict:
        stmt = select(Product).where(
            Product.id == product_id, Product.is_deleted.is_(False)
        )
        product = (await self.db.execute(stmt)).scalar_one_or_none()
        if not product:
            raise ValueError("Product not found")
        if not product.in_stock:
            raise ValueError("Product is out of stock")
        images = product.images or []
        image_url = images[0].get("url") if images and isinstance(images[0], dict) else None
        return {
            "product_id": str(product.id),
            "product_name": product.name,
            "slug": product.slug,
            "quantity": quantity,
            "price": float(product.price),
            "total": round(float(product.price) * quantity, 2),
            "image_url": image_url,
        }

    async def add_item(
        self, cart_id: UUID, product_id: UUID, quantity: int
    ) -> Optional[Order]:
        order = await self.get_active_cart(cart_id)
        if not order:
            return None
        items = list(order.items or [])
        existing = next(
            (i for i, it in enumerate(items) if it.get("product_id") == str(product_id)),
            None,
        )
        if existing is not None:
            new_qty = items[existing].get("quantity", 0) + quantity
            updated = await self._build_cart_item(product_id, new_qty)
            items[existing] = updated
        else:
            items.append(await self._build_cart_item(product_id, quantity))
        order.items = items
        flag_modified(order, "items")
        self._recalculate_totals(order)
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def update_item(
        self, cart_id: UUID, product_id: UUID, quantity: int
    ) -> Optional[Order]:
        order = await self.get_active_cart(cart_id)
        if not order:
            return None
        items = list(order.items or [])
        if quantity <= 0:
            items = [it for it in items if it.get("product_id") != str(product_id)]
        else:
            idx = next(
                (i for i, it in enumerate(items) if it.get("product_id") == str(product_id)),
                None,
            )
            if idx is None:
                items.append(await self._build_cart_item(product_id, quantity))
            else:
                items[idx] = await self._build_cart_item(product_id, quantity)
        order.items = items
        flag_modified(order, "items")
        self._recalculate_totals(order)
        await self.db.flush()
        await self.db.refresh(order)
        return order

    # ── Checkout ───────────────────────────────────────────────────────
    async def checkout(self, cart_id: UUID, data: dict) -> Optional[Order]:
        order = await self.get_active_cart(cart_id)
        if not order:
            return None
        if not order.items:
            raise ValueError("Cart is empty")
        if data.get("pickup_location_id"):
            stmt = select(PickupLocation).where(
                PickupLocation.id == data["pickup_location_id"],
                PickupLocation.is_active.is_(True),
                PickupLocation.is_deleted.is_(False),
            )
            if not (await self.db.execute(stmt)).scalar_one_or_none():
                raise ValueError("Pickup location not found")

        # map request fields → model fields
        order.customer_name = data["customer_name"]
        order.customer_phone = data["customer_phone"]
        order.customer_email = data.get("customer_email")
        order.customer_comment = data.get("comment")
        order.pickup_location_id = data.get("pickup_location_id")
        order.pickup_date = data.get("pickup_date")
        order.utm_source = data.get("utm_source")
        order.utm_medium = data.get("utm_medium")
        order.utm_campaign = data.get("utm_campaign")
        if data.get("session_id"):
            order.session_id = data["session_id"]
        order.status = OrderStatus.PENDING

        await self.db.flush()
        await self.db.refresh(order)
        return order

    # ── Admin ──────────────────────────────────────────────────────────
    async def list_orders(
        self,
        *,
        status: Optional[OrderStatus] = None,
        exclude_carts: bool = True,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Order], int]:
        base = select(Order).where(Order.is_deleted.is_(False))
        if status is not None:
            base = base.where(Order.status == status)
        elif exclude_carts:
            base = base.where(Order.status != OrderStatus.CART)

        total = (
            await self.db.execute(
                select(func.count()).select_from(base.subquery())
            )
        ).scalar_one()

        stmt = base.order_by(Order.created_at.desc()).limit(limit).offset(offset)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, int(total or 0)

    async def get_by_id(self, order_id: UUID) -> Optional[Order]:
        stmt = select(Order).where(
            Order.id == order_id, Order.is_deleted.is_(False)
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def update_status(
        self,
        order_id: UUID,
        new_status: OrderStatus,
        *,
        cancel_reason: Optional[str] = None,
    ) -> Optional[Order]:
        order = await self.get_by_id(order_id)
        if not order:
            return None
        if new_status not in _STATUS_TRANSITIONS.get(order.status, set()):
            raise ValueError(
                f"Cannot transition from {order.status.value} to {new_status.value}"
            )
        now = datetime.now(timezone.utc)
        order.status = new_status
        if new_status == OrderStatus.CONFIRMED:
            order.confirmed_at = now
        elif new_status == OrderStatus.READY:
            order.ready_at = now
        elif new_status == OrderStatus.PICKED_UP:
            order.picked_up_at = now
        elif new_status == OrderStatus.CANCELLED:
            order.cancelled_at = now
            order.cancel_reason = cancel_reason

        await self.db.flush()
        await self.db.refresh(order)
        return order
