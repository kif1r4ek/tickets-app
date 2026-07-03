"""HTTP-роутер авторизации."""

from fastapi import APIRouter, Depends

from ...application.auth_service import AuthService
from ..dependencies import enforce_login_rate_limit, get_auth_service
from ..schemas.auth import LoginIn, LoginOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/login",
    response_model=LoginOut,
    dependencies=[Depends(enforce_login_rate_limit)],
)
def login(
    payload: LoginIn,
    service: AuthService = Depends(get_auth_service),
) -> LoginOut:
    token = service.authenticate(payload.username, payload.password)
    return LoginOut(access_token=token)
