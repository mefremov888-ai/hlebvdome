"""Claude API client wrapper — Anthropic SDK with prompt caching.

Defaults to claude-sonnet-4-6 if ANTHROPIC_API_KEY is set; otherwise the
client returns a deterministic stub so the rest of the platform works
during local dev without API access.
"""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

from app.core.config import get_settings

logger = logging.getLogger("uvinskie.llm")
settings = get_settings()


class LLMClient:
    """Thin Anthropic client wrapper.

    Uses prompt caching by marking the system prompt and any large context
    block as cache_control=ephemeral. Skips the actual API call when no
    key is configured and returns a deterministic placeholder instead so
    that downstream code paths stay exercised.
    """

    def __init__(self, *, model: Optional[str] = None) -> None:
        self.api_key = settings.ANTHROPIC_API_KEY
        self.model = model or settings.CLAUDE_MODEL
        self._client = None
        if self.api_key:
            try:
                from anthropic import AsyncAnthropic  # type: ignore

                self._client = AsyncAnthropic(api_key=self.api_key)
            except ImportError:
                logger.warning("anthropic SDK not installed; LLM calls will be stubbed")
                self._client = None

    @property
    def is_live(self) -> bool:
        return self._client is not None

    async def complete_json(
        self,
        *,
        system: str,
        user: str,
        cached_context: Optional[str] = None,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        """Returns JSON-shaped response. Falls back to a stub when offline."""
        text = await self.complete_text(
            system=system, user=user, cached_context=cached_context, max_tokens=max_tokens
        )
        # Try to parse as JSON; if not, wrap in {"text": ...}
        text = text.strip()
        if text.startswith("```"):
            # strip code fences
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"text": text}

    async def complete_text(
        self,
        *,
        system: str,
        user: str,
        cached_context: Optional[str] = None,
        max_tokens: int = 2048,
    ) -> str:
        if not self._client:
            return self._stub(system=system, user=user)

        # System block with prompt caching
        system_blocks: list[dict[str, Any]] = [
            {"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}
        ]
        user_blocks: list[dict[str, Any]] = []
        if cached_context:
            user_blocks.append(
                {"type": "text", "text": cached_context, "cache_control": {"type": "ephemeral"}}
            )
        user_blocks.append({"type": "text", "text": user})

        try:
            resp = await self._client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_blocks,
                messages=[{"role": "user", "content": user_blocks}],
            )
            parts = [block.text for block in resp.content if getattr(block, "type", None) == "text"]
            return "".join(parts)
        except Exception as e:
            logger.exception("LLM call failed: %s", e)
            return self._stub(system=system, user=user, error=str(e))

    @staticmethod
    def _stub(*, system: str, user: str, error: Optional[str] = None) -> str:
        """Deterministic offline placeholder response."""
        suffix = f"\n[stub: no ANTHROPIC_API_KEY or fallback after error: {error}]" if error else " [stub]"
        return json.dumps(
            {
                "title": "Демо-заголовок",
                "description": (user[:160] + "…") if len(user) > 160 else user,
                "text": f"Сгенерированный черновик для: {user[:80]}{suffix}",
                "ingredients": [],
                "steps": [],
                "tips": "",
            },
            ensure_ascii=False,
        )
