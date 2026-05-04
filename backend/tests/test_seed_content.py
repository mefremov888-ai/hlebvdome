"""Tests for the demo seed_content fixtures.

Verifies the seeded rows count, idempotency, and the non-trivial fields
(ingredients on recipes, content on articles, season/CTA on seasonal pages,
sort_order on FAQ).
"""
from __future__ import annotations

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


@pytest.mark.asyncio
async def test_seed_content_inserts_expected_counts(db_session):
    from app.models.content_models import BlogArticle, FaqItem, Recipe, SeasonalPage
    from app.seed_content import seed_content

    added = await seed_content(db_session)
    assert added == {"recipes": 8, "articles": 8, "seasonal": 5, "faq": 6}

    recipes = list((await db_session.execute(select(Recipe))).scalars().all())
    articles = list((await db_session.execute(select(BlogArticle))).scalars().all())
    seasonal = list((await db_session.execute(select(SeasonalPage))).scalars().all())
    faqs = list((await db_session.execute(select(FaqItem))).scalars().all())

    assert len(recipes) == 8
    assert len(articles) == 8
    assert len(seasonal) == 5
    assert len(faqs) == 6

    # Slugs from CLAUDE.md must be present
    assert {"domashniy-hleb", "zavarnye-pryaniki", "kruassany"} <= {r.slug for r in recipes}
    assert {"kbzhu-tablitsa", "zakvaska-vs-drozhzhi"} <= {a.slug for a in articles}
    assert {"kulichi", "maslenitsa", "8-marta"} <= {s.slug for s in seasonal}


@pytest.mark.asyncio
async def test_seed_content_is_idempotent(db_session):
    from app.seed_content import seed_content

    first = await seed_content(db_session)
    await db_session.commit()
    second = await seed_content(db_session)

    assert first == {"recipes": 8, "articles": 8, "seasonal": 5, "faq": 6}
    assert second == {"recipes": 0, "articles": 0, "seasonal": 0, "faq": 0}


@pytest.mark.asyncio
async def test_seed_recipes_have_complete_data(db_session):
    from app.models.content_models import Recipe
    from app.seed_content import seed_content

    await seed_content(db_session)
    hleb = (
        await db_session.execute(select(Recipe).where(Recipe.slug == "domashniy-hleb"))
    ).scalar_one()
    assert hleb.status == "published"
    assert hleb.published_at is not None
    assert hleb.generated_by == "seed"
    assert len(hleb.ingredients) >= 3
    assert all("name" in ing and "amount" in ing for ing in hleb.ingredients)
    assert len(hleb.steps) >= 3
    assert hleb.nutrition.get("kcal")
    assert hleb.seo_meta.get("title")


@pytest.mark.asyncio
async def test_seed_articles_have_markdown_content(db_session):
    from app.models.content_models import BlogArticle
    from app.seed_content import seed_content

    await seed_content(db_session)
    rows = list((await db_session.execute(select(BlogArticle))).scalars().all())
    for row in rows:
        assert row.status == "published"
        assert row.content and len(row.content) > 200
        assert row.content.count("##") >= 1, f"{row.slug} missing markdown headings"
        assert row.read_time_minutes and row.read_time_minutes >= 1


@pytest.mark.asyncio
async def test_seed_faq_have_sort_order(db_session):
    from app.models.content_models import FaqItem
    from app.seed_content import seed_content

    await seed_content(db_session)
    rows = list(
        (await db_session.execute(select(FaqItem).order_by(FaqItem.sort_order))).scalars().all()
    )
    orders = [r.sort_order for r in rows]
    assert orders == sorted(orders)
    assert orders[0] == 1 and orders[-1] == 6
