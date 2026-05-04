"""Unit tests for AuthService static helpers (hashing, JWT)."""
from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.core.config import get_settings
from app.services.auth_service import AuthService


def test_hash_and_verify_roundtrip():
    h = AuthService.hash_password("correct horse battery staple")
    assert h != "correct horse battery staple"
    assert AuthService.verify_password("correct horse battery staple", h) is True
    assert AuthService.verify_password("wrong", h) is False


def test_hash_password_is_salted():
    a = AuthService.hash_password("same-password")
    b = AuthService.hash_password("same-password")
    assert a != b


def test_create_access_token_payload():
    settings = get_settings()
    token = AuthService.create_access_token(
        user_id="user-1", email="a@b.ru", name="Иван", role="admin"
    )
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    assert payload["sub"] == "user-1"
    assert payload["email"] == "a@b.ru"
    assert payload["name"] == "Иван"
    assert payload["role"] == "admin"
    assert payload["type"] == "access"
    # ~8h ahead of now, give a generous tolerance
    exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    delta = exp - datetime.now(timezone.utc)
    assert timedelta(hours=7, minutes=55) < delta < timedelta(hours=8, minutes=5)


def test_create_refresh_token_payload():
    settings = get_settings()
    token = AuthService.create_refresh_token(user_id="user-1")
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    assert payload["sub"] == "user-1"
    assert payload["type"] == "refresh"
    exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    assert exp - datetime.now(timezone.utc) > timedelta(days=29)


def test_decode_rejects_garbage():
    with pytest.raises(ValueError):
        AuthService.decode_token("not-a-jwt")


def test_decode_rejects_wrong_signature():
    settings = get_settings()
    other = jwt.encode({"sub": "x", "exp": int(time.time()) + 60}, "different-secret", algorithm="HS256")
    with pytest.raises(ValueError):
        AuthService.decode_token(other)
    # sanity-check the legit secret can still decode our tokens
    good = AuthService.create_access_token("u", "e", "n", "admin")
    decoded = AuthService.decode_token(good)
    assert decoded["sub"] == "u"
