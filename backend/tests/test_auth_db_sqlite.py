"""DB-backed AuthService tests using SQLite (with PG type compiler shims)."""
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
async def test_create_and_authenticate(db_session):
    from app.services.auth_service import AuthService

    svc = AuthService(db_session)
    user = await svc.create_user(
        email="admin@uva-hleb.ru", password="admin123", name="Админ"
    )
    assert user.id and user.email == "admin@uva-hleb.ru"
    assert user.password_hash != "admin123"

    authed = await svc.authenticate("admin@uva-hleb.ru", "admin123")
    assert authed is not None and authed.id == user.id
    assert authed.last_login_at is not None


@pytest.mark.asyncio
async def test_authenticate_wrong_password(db_session):
    from app.services.auth_service import AuthService

    svc = AuthService(db_session)
    await svc.create_user(email="a@b.ru", password="right", name="X")
    assert await svc.authenticate("a@b.ru", "wrong") is None


@pytest.mark.asyncio
async def test_authenticate_unknown_email(db_session):
    from app.services.auth_service import AuthService

    svc = AuthService(db_session)
    assert await svc.authenticate("nobody@nowhere.ru", "pw") is None


@pytest.mark.asyncio
async def test_inactive_user_cannot_authenticate(db_session):
    from app.services.auth_service import AuthService

    svc = AuthService(db_session)
    user = await svc.create_user(email="ex@b.ru", password="pw", name="Ex")
    user.is_active = False
    await db_session.flush()
    assert await svc.authenticate("ex@b.ru", "pw") is None
