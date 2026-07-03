"""Сборка зависимостей FastAPI (Composition Root).

Здесь фреймворк «склеивает» слои: сессия БД → репозиторий → сервис,
проверка админского токена и ограничение попыток входа.
"""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..application.auth_service import AuthService
from ..application.ticket_service import TicketService
from ..core.config import settings
from ..core.password import verify_password
from ..core.rate_limit import RateLimiter
from ..core.security import create_token, verify_token
from ..domain.exceptions import AdminRequiredError, AuthRequiredError, RateLimitedError
from ..infrastructure.database import get_db
from ..infrastructure.repositories.ticket_repository import TicketRepository

_bearer = HTTPBearer(auto_error=False)

# Общий на процесс ограничитель попыток входа.
login_rate_limiter = RateLimiter(
    max_attempts=settings.login_rate_limit_max,
    window_seconds=settings.login_rate_limit_window,
)


def get_ticket_service(db: Session = Depends(get_db)) -> TicketService:
    return TicketService(TicketRepository(db))


def get_auth_service() -> AuthService:
    return AuthService(
        admin_username=settings.admin_username,
        admin_password_hash=settings.admin_password_hash,
        verify_password=verify_password,
        issue_token=create_token,
    )


def enforce_login_rate_limit(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    if not login_rate_limiter.allow(client):
        raise RateLimitedError()


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    """Пропускает запрос только с валидным админским токеном."""
    if credentials is None:
        raise AuthRequiredError()
    username = verify_token(credentials.credentials)
    if username != settings.admin_username:
        raise AdminRequiredError()
    return username
