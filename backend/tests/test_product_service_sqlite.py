"""End-to-end-ish ProductService test on SQLite.

Models declare JSONB / UUID columns from the Postgres dialect; we register
SQLite compiler overrides so the same metadata can build a sqlite schema.
This gives us real SQL coverage without spinning up a Postgres instance.
"""
from __future__ import annotations

import pytest
import pytest_asyncio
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
    # Late import so the @compiles hooks above are registered first.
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
async def test_create_and_list_categories(db_session):
    from app.services.product_service import ProductService

    svc = ProductService(db_session)
    a = await svc.create_category({"name": "Хлеб", "slug": "hleb", "sort_order": 1})
    b = await svc.create_category({"name": "Пряники", "slug": "pryaniki", "sort_order": 2})
    cats = await svc.list_categories()
    slugs = [c.slug for c in cats]
    assert slugs == ["hleb", "pryaniki"]
    assert a.id and b.id


@pytest.mark.asyncio
async def test_get_category_by_slug_and_soft_delete(db_session):
    from app.services.product_service import ProductService

    svc = ProductService(db_session)
    cat = await svc.create_category({"name": "Печенье", "slug": "pechenye"})
    found = await svc.get_category_by_slug("pechenye")
    assert found is not None and found.id == cat.id

    assert await svc.delete_category(cat.id) is True
    # Soft-deleted rows are filtered out
    assert await svc.get_category_by_slug("pechenye") is None
    assert (await svc.list_categories()) == []


@pytest.mark.asyncio
async def test_product_crud_and_filters(db_session):
    from app.services.product_service import ProductService

    svc = ProductService(db_session)
    cat = await svc.create_category({"name": "Хлеб", "slug": "hleb"})

    p1 = await svc.create_product({
        "name": "Бородинский", "slug": "borodinskiy", "price": 75.0,
        "category_id": cat.id, "is_featured": True, "in_stock": True,
    })
    p2 = await svc.create_product({
        "name": "Батон", "slug": "baton", "price": 45.0,
        "category_id": cat.id, "is_featured": False, "in_stock": True,
    })

    items, total = await svc.list_products(category_slug="hleb")
    assert total == 2
    assert {x.slug for x in items} == {"borodinskiy", "baton"}

    items, total = await svc.list_products(featured=True)
    assert total == 1 and items[0].id == p1.id

    # Update
    updated = await svc.update_product(p2.id, {"price": 50.0})
    assert updated is not None and updated.price == 50.0

    # Soft delete drops it from listings
    assert await svc.delete_product(p1.id) is True
    items, total = await svc.list_products()
    assert total == 1 and items[0].id == p2.id


@pytest.mark.asyncio
async def test_create_product_rejects_unknown_category(db_session):
    import uuid as _uuid

    from app.services.product_service import ProductService

    svc = ProductService(db_session)
    with pytest.raises(ValueError):
        await svc.create_product({
            "name": "Ничей", "slug": "nichey", "price": 1.0,
            "category_id": _uuid.uuid4(),
        })
