"""Юнит-тесты AuthService: внедрённые зависимости, пароль сравнивается по хешу."""

import pytest

from app.application.auth_service import AuthService
from app.core.password import hash_password, verify_password
from app.domain.exceptions import InvalidCredentialsError


def make_service():
    return AuthService(
        admin_username="admin",
        admin_password_hash=hash_password("secret"),
        verify_password=verify_password,
        issue_token=lambda username: f"token-for-{username}",
    )


def test_authenticate_success_issues_token():
    assert make_service().authenticate("admin", "secret") == "token-for-admin"


def test_authenticate_wrong_password_raises():
    with pytest.raises(InvalidCredentialsError):
        make_service().authenticate("admin", "wrong")


def test_authenticate_wrong_username_raises():
    with pytest.raises(InvalidCredentialsError):
        make_service().authenticate("root", "secret")
