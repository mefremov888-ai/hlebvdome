"""Pytest fixtures shared across the test suite.

The full app uses Postgres + JSONB/UUID dialect types that don't translate
to SQLite, so the unit-test layer skips the lifespan DB bootstrap and only
exercises code paths that don't need real persistence.

Integration tests that need a database are tagged @pytest.mark.integration
and are skipped unless POSTGRES_TEST_URL is set in the environment.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

# Ensure the backend package is importable when pytest is invoked from any cwd.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Force a deterministic secret for token tests, and a harmless DB URL so
# Settings() doesn't fail validation during import.
os.environ.setdefault("SECRET_KEY", "test-secret-key-please-change")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000")


@pytest.fixture
def app_no_lifespan(monkeypatch):
    """FastAPI app with init_db/close_db neutered.

    Lets us boot the app inside a TestClient without requiring Postgres.
    """
    monkeypatch.setattr("app.core.database.init_db", AsyncMock(return_value=None))
    monkeypatch.setattr("app.core.database.close_db", AsyncMock(return_value=None))
    monkeypatch.setattr("app.main.init_db", AsyncMock(return_value=None))
    monkeypatch.setattr("app.main.close_db", AsyncMock(return_value=None))
    from app.main import app
    return app


@pytest.fixture
def client(app_no_lifespan):
    from fastapi.testclient import TestClient
    with TestClient(app_no_lifespan) as c:
        yield c


def pytest_collection_modifyitems(config, items):
    """Auto-skip @pytest.mark.integration tests when no test DB is set."""
    if os.environ.get("POSTGRES_TEST_URL"):
        return
    skip_integration = pytest.mark.skip(
        reason="needs POSTGRES_TEST_URL env var pointing at a test database"
    )
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_integration)
