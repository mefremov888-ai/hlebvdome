"""Notification Service — email + Telegram dispatch for leads, orders, alerts.

Real send is wrapped so that missing SMTP/Telegram credentials degrade
gracefully to a structured log entry. Each call returns a dict describing
which channels were attempted and their per-channel result.
"""
from __future__ import annotations

import asyncio
import json
import logging
import smtplib
from email.message import EmailMessage
from typing import Any, Optional

import httpx

from app.core.config import get_settings

logger = logging.getLogger("uvinskie.notifications")
settings = get_settings()


class NotificationService:
    def __init__(self) -> None:
        self.settings = settings

    # ── Public dispatchers ─────────────────────────────────────────────
    async def notify_new_lead(self, lead: dict[str, Any]) -> dict[str, Any]:
        subject = f"Новая заявка с сайта: {lead.get('name') or 'без имени'}"
        body = self._format_lead_body(lead)
        return await self._dispatch(subject, body, payload={"type": "lead", "lead": lead})

    async def notify_new_order(self, order: dict[str, Any]) -> dict[str, Any]:
        subject = f"Новый заказ #{order.get('order_number')}"
        body = self._format_order_body(order)
        return await self._dispatch(subject, body, payload={"type": "order", "order": order})

    async def notify_status_change(
        self, *, entity: str, entity_id: str, from_status: str, to_status: str, actor: str
    ) -> dict[str, Any]:
        subject = f"{entity} {entity_id}: {from_status} → {to_status}"
        body = f"{actor} изменил статус {entity} {entity_id}: {from_status} → {to_status}"
        return await self._dispatch(
            subject,
            body,
            payload={
                "type": "status_change",
                "entity": entity,
                "entity_id": entity_id,
                "from": from_status,
                "to": to_status,
                "actor": actor,
            },
        )

    # ── Channel implementations ────────────────────────────────────────
    async def _dispatch(self, subject: str, body: str, *, payload: dict[str, Any]) -> dict[str, Any]:
        result = {"email": None, "telegram": None, "log": True}
        logger.info("notification: %s | %s", subject, json.dumps(payload, ensure_ascii=False, default=str))

        tasks: list[asyncio.Task] = []
        if self.settings.SMTP_HOST and self.settings.SMTP_USER:
            tasks.append(asyncio.create_task(self._send_email(subject, body)))
        if self.settings.TELEGRAM_BOT_TOKEN and self.settings.TELEGRAM_CHAT_ID:
            tasks.append(asyncio.create_task(self._send_telegram(f"<b>{subject}</b>\n\n{body}")))

        if tasks:
            outcomes = await asyncio.gather(*tasks, return_exceptions=True)
            idx = 0
            if self.settings.SMTP_HOST and self.settings.SMTP_USER:
                result["email"] = self._serialize_outcome(outcomes[idx]); idx += 1
            if self.settings.TELEGRAM_BOT_TOKEN and self.settings.TELEGRAM_CHAT_ID:
                result["telegram"] = self._serialize_outcome(outcomes[idx])
        return result

    async def _send_email(self, subject: str, body: str) -> str:
        recipient = self.settings.SMTP_USER  # default to operator inbox
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.settings.SMTP_USER or "no-reply@uva-hleb.ru"
        msg["To"] = recipient
        msg.set_content(body)

        def _send() -> None:
            with smtplib.SMTP(self.settings.SMTP_HOST, self.settings.SMTP_PORT, timeout=10) as smtp:
                smtp.starttls()
                if self.settings.SMTP_USER and self.settings.SMTP_PASSWORD:
                    smtp.login(self.settings.SMTP_USER, self.settings.SMTP_PASSWORD)
                smtp.send_message(msg)

        await asyncio.to_thread(_send)
        return "sent"

    async def _send_telegram(self, html_text: str) -> str:
        url = f"https://api.telegram.org/bot{self.settings.TELEGRAM_BOT_TOKEN}/sendMessage"
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                url,
                json={
                    "chat_id": self.settings.TELEGRAM_CHAT_ID,
                    "text": html_text,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                },
            )
            r.raise_for_status()
        return "sent"

    # ── Body formatting ────────────────────────────────────────────────
    @staticmethod
    def _format_lead_body(lead: dict[str, Any]) -> str:
        lines = [
            f"Имя: {lead.get('name') or '—'}",
            f"Телефон: {lead.get('phone') or '—'}",
            f"Email: {lead.get('email') or '—'}",
            f"Сообщение: {lead.get('message') or '—'}",
            f"Источник: {lead.get('source') or '—'}",
        ]
        if lead.get("utm_source"):
            lines.append(f"UTM: {lead.get('utm_source')}/{lead.get('utm_medium')}/{lead.get('utm_campaign')}")
        return "\n".join(lines)

    @staticmethod
    def _format_order_body(order: dict[str, Any]) -> str:
        items = order.get("items") or []
        item_lines = [
            f"  • {it.get('product_name')} × {it.get('quantity')} — {it.get('total')} ₽"
            for it in items
        ]
        return "\n".join(
            [
                f"Заказ #{order.get('order_number')}",
                f"Покупатель: {order.get('customer_name')} ({order.get('customer_phone')})",
                f"Email: {order.get('customer_email') or '—'}",
                f"Самовывоз: {order.get('pickup_location_id') or '—'}",
                f"Дата: {order.get('pickup_date') or '—'}",
                "",
                "Состав:",
                *item_lines,
                "",
                f"Итого: {order.get('total')} ₽",
                f"Комментарий: {order.get('customer_comment') or '—'}",
            ]
        )

    @staticmethod
    def _serialize_outcome(outcome: Any) -> str:
        if isinstance(outcome, Exception):
            return f"failed: {outcome.__class__.__name__}: {outcome}"
        return str(outcome)
