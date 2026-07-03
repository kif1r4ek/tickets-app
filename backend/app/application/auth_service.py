"""Сценарий авторизации администратора.

Зависимости (учётные данные, проверка пароля и выпуск токена) передаются в
конструктор, поэтому сервис не привязан к глобальным настройкам и легко
тестируется (DIP). Пароль хранится и сравнивается только в виде хеша.
"""

from collections.abc import Callable

from ..core.security import constant_time_equals
from ..domain.exceptions import InvalidCredentialsError


class AuthService:
    def __init__(
        self,
        *,
        admin_username: str,
        admin_password_hash: str,
        verify_password: Callable[[str, str], bool],
        issue_token: Callable[[str], str],
    ) -> None:
        self._admin_username = admin_username
        self._admin_password_hash = admin_password_hash
        self._verify_password = verify_password
        self._issue_token = issue_token

    def authenticate(self, username: str, password: str) -> str:
        """Проверяет креды и возвращает bearer-токен либо бросает исключение."""
        username_ok = constant_time_equals(username, self._admin_username)
        password_ok = self._verify_password(password, self._admin_password_hash)
        if not (username_ok and password_ok):
            raise InvalidCredentialsError()
        return self._issue_token(username)
