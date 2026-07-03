"""Конфигурация приложения.

Все параметры читаются из переменных окружения (удобно для Docker),
у каждого есть разумное значение по умолчанию для локального запуска.
В production включаются проверки безопасности (см. `_validate`).
"""

import os
import secrets

from .password import hash_password

# Для локального запуска (без Docker) подхватываем секреты из .env, если он есть.
# Существующие переменные окружения при этом не переопределяются.
try:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
except ImportError:  # pragma: no cover - dotenv не обязателен в проде/контейнере
    pass

_INSECURE_SECRETS = {"", "change-me-in-production", "change-me-please-generate-a-random-secret"}


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class ConfigError(RuntimeError):
    """Некорректная/небезопасная конфигурация (например, дефолтный секрет в проде)."""


class Settings:
    def __init__(self) -> None:
        self.environment: str = os.getenv("ENVIRONMENT", "development").lower()

        # Строка подключения к БД. По умолчанию — файл SQLite в рабочей папке.
        self.database_url: str = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")

        # Единственный админ (по ТЗ), нужен только для удаления заявок.
        self.admin_username: str = os.getenv("ADMIN_USERNAME", "admin")
        # Пароль хранится ТОЛЬКО в виде хеша. Готовый хеш можно передать напрямую
        # (ADMIN_PASSWORD_HASH), иначе он вычисляется из ADMIN_PASSWORD при старте.
        password_hash = os.getenv("ADMIN_PASSWORD_HASH")
        self.admin_password_hash: str = password_hash or hash_password(
            os.getenv("ADMIN_PASSWORD", "admin")
        )

        # Время жизни токена и секрет для его подписи.
        self.token_ttl_seconds: int = int(os.getenv("TOKEN_TTL_SECONDS", 12 * 60 * 60))
        self._raw_secret: str | None = os.getenv("SECRET_KEY")
        # Если секрет не задан — генерируем при старте (перезапуск инвалидирует токены).
        self.secret_key: bytes = (
            self._raw_secret.encode() if self._raw_secret else secrets.token_bytes(32)
        )

        # Разрешённые источники для CORS (для dev-режима с Vite на 5173).
        self.cors_origins: list[str] = _split_csv(
            os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        )

        # Ограничение попыток входа: не более N за окно (секунды).
        self.login_rate_limit_max: int = int(os.getenv("LOGIN_RATE_LIMIT_MAX", 5))
        self.login_rate_limit_window: int = int(
            os.getenv("LOGIN_RATE_LIMIT_WINDOW", 60)
        )

        self.log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()

        self._validate()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    def _validate(self) -> None:
        if self.is_production and (self._raw_secret or "") in _INSECURE_SECRETS:
            raise ConfigError(
                "В production необходимо задать надёжный SECRET_KEY "
                "(переменная окружения)."
            )


settings = Settings()
