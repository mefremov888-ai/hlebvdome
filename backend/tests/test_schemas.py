"""Pydantic schema validation tests for the public API contract."""
from __future__ import annotations

from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.auth import LoginRequest, TokenPair, UserOut
from app.schemas.product import ProductCategoryCreate, ProductCreate, ProductUpdate


# ── auth ──────────────────────────────────────────────────────────────────
def test_login_request_accepts_normal_input():
    req = LoginRequest(email="admin@uva-hleb.ru", password="admin123")
    assert req.email == "admin@uva-hleb.ru"


def test_login_request_rejects_empty_password():
    with pytest.raises(ValidationError):
        LoginRequest(email="x@y.ru", password="")


def test_token_pair_minimum_shape():
    tp = TokenPair(access_token="a", refresh_token="r")
    assert tp.token_type == "bearer"
    assert tp.user is None


def test_user_out_from_attributes():
    class FakeUser:
        id = uuid4()
        email = "a@b.ru"
        name = "Иван Петров"
        role = "admin"

    out = UserOut.model_validate(FakeUser())
    assert out.email == "a@b.ru"
    assert out.role == "admin"


# ── products ──────────────────────────────────────────────────────────────
def test_product_create_defaults():
    p = ProductCreate(name="Хлеб", slug="hleb")
    assert p.price == 0.0
    assert p.currency == "RUB"
    assert p.in_stock is True
    assert p.images == []
    assert p.attributes == {}


def test_product_create_rejects_blank_name():
    with pytest.raises(ValidationError):
        ProductCreate(name="", slug="hleb")


def test_product_update_is_fully_optional():
    upd = ProductUpdate()
    # All fields default to None — valid PATCH-style payload
    assert upd.model_dump(exclude_none=True) == {}


def test_product_category_create_required_fields():
    cat = ProductCategoryCreate(name="Хлеб", slug="hleb")
    assert cat.sort_order == 0
    assert cat.parent_id is None


def test_product_category_rejects_missing_slug():
    with pytest.raises(ValidationError):
        ProductCategoryCreate(name="Хлеб")  # type: ignore[call-arg]
