"""Работа с токенами и константное сравнение секретов.

Токен — HMAC-подписанная строка (stateless, без хранения сессий в БД).
Осознанно выбран минимальный, но корректный вариант вместо JWT-библиотеки:
подпись проверяется через ``hmac.compare_digest`` (защита от timing-атак).
"""

import base64
import hashlib
import hmac
import json
import time

from .config import settings


def _sign(payload: bytes) -> str:
    return hmac.new(settings.secret_key, payload, hashlib.sha256).hexdigest()


def create_token(username: str) -> str:
    payload = json.dumps(
        {"sub": username, "exp": int(time.time()) + settings.token_ttl_seconds}
    ).encode()
    payload_b64 = base64.urlsafe_b64encode(payload).decode().rstrip("=")
    return f"{payload_b64}.{_sign(payload)}"


def verify_token(token: str) -> str | None:
    """Возвращает имя пользователя или None, если токен невалиден/просрочен."""
    try:
        payload_b64, signature = token.split(".", 1)
        padding = "=" * (-len(payload_b64) % 4)
        payload = base64.urlsafe_b64decode(payload_b64 + padding)
        if not hmac.compare_digest(_sign(payload), signature):
            return None
        data = json.loads(payload)
        if data.get("exp", 0) < time.time():
            return None
        return data.get("sub")
    except Exception:
        return None


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a, b)
