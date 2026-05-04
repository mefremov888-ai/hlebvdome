"""Smoke tests against the FastAPI app with the DB lifespan stubbed."""
from __future__ import annotations


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "healthy"
    assert "app" in body


def test_openapi_loads(client):
    res = client.get("/openapi.json")
    assert res.status_code == 200
    spec = res.json()
    assert spec["info"]["version"] == "1.0.0"
    paths = spec.get("paths", {})
    # Check the major route prefixes are wired up
    assert any(p.startswith("/api/v1/auth") for p in paths)
    assert any(p.startswith("/api/v1/products") for p in paths)
    assert any(p.startswith("/api/v1/orders") for p in paths)
    assert any(p.startswith("/api/v1/seo") for p in paths)
    assert any(p.startswith("/api/v1/content") for p in paths)


def test_unknown_path_returns_404(client):
    res = client.get("/api/v1/this-route-does-not-exist")
    assert res.status_code == 404


def test_login_validation_error_returns_422(client):
    # Empty password should be rejected by LoginRequest before it reaches the DB
    res = client.post("/api/v1/auth/login", json={"email": "a@b.ru", "password": ""})
    assert res.status_code == 422
