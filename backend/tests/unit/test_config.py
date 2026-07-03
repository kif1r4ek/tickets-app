"""Юнит-тесты конфигурации (чтение переменных окружения, проверки безопасности)."""

import pytest

from app.core.config import ConfigError, Settings, _split_csv
from app.core.password import verify_password


def test_split_csv_trims_and_drops_empty():
    assert _split_csv("a, b ,,c ") == ["a", "b", "c"]


def test_defaults_used_without_env(monkeypatch):
    for var in (
        "DATABASE_URL",
        "ADMIN_USERNAME",
        "ADMIN_PASSWORD",
        "ADMIN_PASSWORD_HASH",
        "SECRET_KEY",
        "CORS_ORIGINS",
        "ENVIRONMENT",
    ):
        monkeypatch.delenv(var, raising=False)
    settings = Settings()
    assert settings.database_url.startswith("sqlite")
    assert settings.admin_username == "admin"
    assert settings.environment == "development"
    assert settings.is_production is False
    # Пароль по умолчанию ("admin") хранится только в виде хеша.
    assert settings.admin_password_hash != "admin"
    assert verify_password("admin", settings.admin_password_hash)
    assert len(settings.secret_key) == 32


def test_env_overrides_are_applied(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "topsecret-value")
    monkeypatch.setenv("ADMIN_USERNAME", "root")
    monkeypatch.setenv("ADMIN_PASSWORD", "p@ss")
    monkeypatch.delenv("ADMIN_PASSWORD_HASH", raising=False)
    monkeypatch.setenv("CORS_ORIGINS", "http://a, http://b")
    settings = Settings()
    assert settings.secret_key == b"topsecret-value"
    assert settings.admin_username == "root"
    assert verify_password("p@ss", settings.admin_password_hash)
    assert settings.cors_origins == ["http://a", "http://b"]


def test_explicit_password_hash_is_used_verbatim(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", "pbkdf2_sha256$1$aa$bb")
    settings = Settings()
    assert settings.admin_password_hash == "pbkdf2_sha256$1$aa$bb"


def test_production_requires_strong_secret(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(ConfigError):
        Settings()


def test_production_with_strong_secret_ok(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("SECRET_KEY", "a-very-strong-secret-value")
    settings = Settings()
    assert settings.is_production is True
