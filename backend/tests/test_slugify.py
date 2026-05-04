"""Tests for the Cyrillic-aware slugify helper used by ContentAgent."""
from __future__ import annotations

from app.agents.content_agent import slugify


def test_basic_cyrillic():
    assert slugify("Домашний хлеб") == "domashniy-hleb"


def test_strips_punctuation():
    assert slugify("Рецепт: ПРЯНИКИ! (новый)") == "retsept-pryaniki-novyy"


def test_collapses_dashes():
    assert slugify("---а   б---") == "a-b"


def test_drops_yo_and_soft_signs():
    # ё → yo, ь/ъ → ""
    out = slugify("ёлка объект подъезд")
    assert out == "yolka-obekt-podezd"


def test_returns_ascii_only():
    out = slugify("Курник с грибами и сыром")
    assert all(ch.isascii() for ch in out)


def test_truncates_to_120_chars():
    long_text = "очень длинное название " * 20
    assert len(slugify(long_text)) <= 120


def test_empty_input():
    assert slugify("") == ""
    assert slugify("!!!") == ""
