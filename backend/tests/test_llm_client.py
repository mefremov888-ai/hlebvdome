"""Tests for the LLMClient — stub fallback + JSON parsing behaviour."""
from __future__ import annotations

import json

import pytest

from app.agents.llm_client import LLMClient


@pytest.fixture
def offline_llm(monkeypatch):
    """Force the client into stub mode regardless of ambient env."""
    monkeypatch.setattr("app.agents.llm_client.settings.ANTHROPIC_API_KEY", None)
    return LLMClient()


def test_offline_client_is_not_live(offline_llm):
    assert offline_llm.is_live is False


@pytest.mark.asyncio
async def test_complete_text_returns_stub_when_offline(offline_llm):
    text = await offline_llm.complete_text(system="sys", user="как испечь хлеб")
    # Stub returns a JSON string we can parse
    parsed = json.loads(text)
    assert "title" in parsed
    assert parsed["description"]


@pytest.mark.asyncio
async def test_complete_json_parses_stub(offline_llm):
    out = await offline_llm.complete_json(system="sys", user="закваска или дрожжи")
    assert isinstance(out, dict)
    assert "title" in out
    assert "description" in out


@pytest.mark.asyncio
async def test_complete_json_handles_fenced_code_block(offline_llm, monkeypatch):
    async def fake_text(**kwargs):
        return "```json\n{\"title\": \"x\", \"steps\": [1, 2, 3]}\n```"
    monkeypatch.setattr(offline_llm, "complete_text", fake_text)
    out = await offline_llm.complete_json(system="s", user="u")
    assert out == {"title": "x", "steps": [1, 2, 3]}


@pytest.mark.asyncio
async def test_complete_json_wraps_non_json(offline_llm, monkeypatch):
    async def fake_text(**kwargs):
        return "просто текст без JSON"
    monkeypatch.setattr(offline_llm, "complete_text", fake_text)
    out = await offline_llm.complete_json(system="s", user="u")
    assert out == {"text": "просто текст без JSON"}
