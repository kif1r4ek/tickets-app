"""Юнит-тесты in-memory rate limiter."""

import app.core.rate_limit as rate_limit_module
from app.core.rate_limit import RateLimiter


def test_allows_up_to_max_then_blocks():
    limiter = RateLimiter(max_attempts=2, window_seconds=60)
    assert limiter.allow("k")
    assert limiter.allow("k")
    assert not limiter.allow("k")


def test_keys_are_independent():
    limiter = RateLimiter(max_attempts=1, window_seconds=60)
    assert limiter.allow("a")
    assert limiter.allow("b")
    assert not limiter.allow("a")


def test_reset_clears_state():
    limiter = RateLimiter(max_attempts=1, window_seconds=60)
    assert limiter.allow("k")
    assert not limiter.allow("k")
    limiter.reset()
    assert limiter.allow("k")


def test_window_expiry(monkeypatch):
    clock = {"now": 1000.0}
    monkeypatch.setattr(rate_limit_module.time, "monotonic", lambda: clock["now"])
    limiter = RateLimiter(max_attempts=1, window_seconds=10)
    assert limiter.allow("k")
    assert not limiter.allow("k")
    clock["now"] += 11  # окно прошло
    assert limiter.allow("k")
