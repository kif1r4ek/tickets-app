"""Юнит-тесты сопоставления доменных исключений и HTTP-кодов."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.errors import _status_for, register_error_handlers
from app.domain.exceptions import (
    AdminRequiredError,
    AuthRequiredError,
    DomainError,
    InvalidCredentialsError,
    NoFieldsToUpdateError,
    RateLimitedError,
    TicketClosedError,
    TicketNotFoundError,
)


def test_known_errors_map_to_expected_codes():
    assert _status_for(TicketNotFoundError(1)) == 404
    assert _status_for(TicketClosedError(1, "удаление")) == 409
    assert _status_for(NoFieldsToUpdateError()) == 422
    assert _status_for(InvalidCredentialsError()) == 401
    assert _status_for(AuthRequiredError()) == 401
    assert _status_for(AdminRequiredError()) == 403
    assert _status_for(RateLimitedError()) == 429


def test_unknown_domain_error_falls_back_to_400():
    assert _status_for(DomainError()) == 400


def test_unexpected_exception_returns_500():
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/boom")
    def boom():
        raise RuntimeError("bang")

    client = TestClient(app, raise_server_exceptions=False)
    resp = client.get("/boom")
    assert resp.status_code == 500
    assert resp.json() == {"detail": "Внутренняя ошибка сервера"}
