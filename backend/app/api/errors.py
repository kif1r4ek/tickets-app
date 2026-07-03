"""Перевод доменных исключений в HTTP-ответы.

Благодаря этому бизнес-слой не знает про HTTP, а все ошибки приходят
клиенту в едином формате ``{"detail": "сообщение на русском"}``.
Ошибки уровня 5xx/неожиданные исключения логируются.
"""

import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ..domain.exceptions import (
    AdminRequiredError,
    AuthRequiredError,
    DomainError,
    InvalidCredentialsError,
    NoFieldsToUpdateError,
    RateLimitedError,
    TicketClosedError,
    TicketNotFoundError,
)

logger = logging.getLogger("app.errors")

# Сопоставление типа исключения и HTTP-кода.
_STATUS_MAP: list[tuple[type[DomainError], int]] = [
    (TicketNotFoundError, status.HTTP_404_NOT_FOUND),
    (TicketClosedError, status.HTTP_409_CONFLICT),
    (NoFieldsToUpdateError, status.HTTP_422_UNPROCESSABLE_ENTITY),
    (InvalidCredentialsError, status.HTTP_401_UNAUTHORIZED),
    (AuthRequiredError, status.HTTP_401_UNAUTHORIZED),
    (AdminRequiredError, status.HTTP_403_FORBIDDEN),
    (RateLimitedError, status.HTTP_429_TOO_MANY_REQUESTS),
]


def _status_for(exc: DomainError) -> int:
    for exc_type, code in _STATUS_MAP:
        if isinstance(exc, exc_type):
            return code
    return status.HTTP_400_BAD_REQUEST


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def _handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=_status_for(exc), content={"detail": str(exc)}
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "-")
        logger.exception(
            "Необработанная ошибка при %s %s",
            request.method,
            request.url.path,
            extra={"request_id": request_id},
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Внутренняя ошибка сервера"},
        )
