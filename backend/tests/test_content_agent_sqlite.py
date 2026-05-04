"""ContentAgent end-to-end test against SQLite + stub LLM.

Verifies the agent persists a Recipe row driven by deterministic JSON
returned by an offline LLMClient.
"""
from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles


@compiles(JSONB, "sqlite")
def _jsonb_sqlite(element, compiler, **kw):  # type: ignore[unused-argument]
    return "JSON"


@compiles(UUID, "sqlite")
def _uuid_sqlite(element, compiler, **kw):  # type: ignore[unused-argument]
    return "CHAR(36)"


@pytest_asyncio.fixture
async def db_session():
    from app.models import auth_models, content_models, order_models, seo_models  # noqa: F401
    from app.models.models import Base

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session
    await engine.dispose()


def _fake_llm(payload: dict[str, Any]):
    from app.agents.llm_client import LLMClient

    llm = LLMClient.__new__(LLMClient)
    llm.api_key = None
    llm.model = "stub"
    llm._client = None
    llm.complete_json = AsyncMock(return_value=payload)
    llm.complete_text = AsyncMock(return_value=json.dumps(payload, ensure_ascii=False))
    return llm


@pytest.mark.asyncio
async def test_generate_recipe_persists_row(db_session):
    from app.agents.content_agent import ContentAgent
    from app.models.content_models import Recipe

    payload = {
        "title": "Домашний хлеб на закваске",
        "description": "Классический рецепт",
        "prep_time_minutes": 30,
        "cook_time_minutes": 45,
        "total_time_minutes": 75,
        "difficulty": "medium",
        "servings": 8,
        "ingredients": [{"name": "Мука", "amount": 500, "unit": "г"}],
        "steps": [{"step": 1, "text": "Замесить тесто"}],
        "nutrition": {"kcal": 220, "protein": 7, "fat": 1, "carbs": 45},
        "tips": "Дайте тесту подойти.",
    }
    agent = ContentAgent(db_session, llm=_fake_llm(payload))
    action = await agent.execute(
        task="domashniy hleb", target_type="recipe", context={"keyword": "домашний хлеб"}
    )

    assert action.status == "completed"
    assert action.result and action.result["type"] == "recipe"

    rows = list((await db_session.execute(select(Recipe))).scalars().all())
    assert len(rows) == 1
    r = rows[0]
    assert r.slug == "domashniy-hleb-na-zakvaske"
    assert r.servings == 8
    assert r.status == "draft"
    assert r.generated_by == "claude"


@pytest.mark.asyncio
async def test_unique_slug_appends_suffix(db_session):
    from app.agents.content_agent import ContentAgent
    from app.models.content_models import Recipe

    payload = {"title": "Хлеб", "description": "x", "servings": 4}
    agent = ContentAgent(db_session, llm=_fake_llm(payload))

    a = await agent.execute(task="x", target_type="recipe", context={"keyword": "хлеб"})
    b = await agent.execute(task="x", target_type="recipe", context={"keyword": "хлеб"})

    assert a.status == "completed" and b.status == "completed"
    rows = list((await db_session.execute(select(Recipe))).scalars().all())
    slugs = sorted(r.slug for r in rows)
    assert slugs == ["hleb", "hleb-2"]


@pytest.mark.asyncio
async def test_unsupported_target_marks_action_failed(db_session):
    from app.agents.content_agent import ContentAgent

    agent = ContentAgent(db_session, llm=_fake_llm({"title": "x"}))
    action = await agent.execute(task="x", target_type="poem", context={})
    assert action.status == "failed"
    assert "Unsupported target_type" in (action.error or "")
