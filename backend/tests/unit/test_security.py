"""Юнит-тесты токенов и безопасного сравнения (core.security)."""

from app.core import config, security


def test_token_roundtrip_returns_username():
    token = security.create_token("admin")
    assert security.verify_token(token) == "admin"


def test_garbage_token_returns_none():
    assert security.verify_token("это-не-токен") is None


def test_tampered_signature_returns_none():
    token = security.create_token("admin")
    payload, signature = token.split(".", 1)
    # Портим подпись, меняя последний символ.
    broken = signature[:-1] + ("0" if signature[-1] != "0" else "1")
    assert security.verify_token(f"{payload}.{broken}") is None


def test_expired_token_returns_none(monkeypatch):
    monkeypatch.setattr(config.settings, "token_ttl_seconds", -10)
    token = security.create_token("admin")
    assert security.verify_token(token) is None


def test_constant_time_equals():
    assert security.constant_time_equals("secret", "secret") is True
    assert security.constant_time_equals("secret", "other") is False
