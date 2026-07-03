"""Юнит-тесты health-check (ветки ok / БД недоступна)."""

from app.api.routers.health import health


class _OkDB:
    def execute(self, *args):
        return None


class _BadDB:
    def execute(self, *args):
        raise RuntimeError("db down")


def test_health_ok():
    assert health(_OkDB()) == {"status": "ok", "database": "ok"}


def test_health_db_down_returns_503():
    resp = health(_BadDB())
    assert resp.status_code == 503
