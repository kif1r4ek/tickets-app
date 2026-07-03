"""Простой in-memory rate limiter со скользящим окном.

Для одного процесса/тестового задания этого достаточно. В проде за несколькими
инстансами — вынести состояние в Redis (тот же интерфейс).
"""

import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_attempts: int, window_seconds: float) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        """Регистрирует попытку и возвращает False, если лимит исчерпан."""
        now = time.monotonic()
        hits = self._hits[key]
        boundary = now - self.window_seconds
        while hits and hits[0] <= boundary:
            hits.popleft()
        if len(hits) >= self.max_attempts:
            return False
        hits.append(now)
        return True

    def reset(self) -> None:
        self._hits.clear()
