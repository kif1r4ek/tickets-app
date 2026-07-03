"""Доменные исключения.

Бизнес-логика бросает эти исключения, ничего не зная про HTTP.
Слой API (`api/errors.py`) переводит их в коды ответов и сообщения.
"""


class DomainError(Exception):
    """Базовое доменное исключение."""


class TicketNotFoundError(DomainError):
    def __init__(self, ticket_id: int) -> None:
        self.ticket_id = ticket_id
        super().__init__(f"Заявка с id={ticket_id} не найдена")


class TicketClosedError(DomainError):
    """Заявка завершена (done) — операция над ней запрещена."""

    def __init__(self, ticket_id: int, action: str) -> None:
        self.ticket_id = ticket_id
        self.action = action
        super().__init__(f"Заявка №{ticket_id} завершена (done): {action} запрещено")


class NoFieldsToUpdateError(DomainError):
    def __init__(self) -> None:
        super().__init__("Не передано ни одного поля для обновления")


class InvalidCredentialsError(DomainError):
    def __init__(self) -> None:
        super().__init__("Неверный логин или пароль")


class AuthRequiredError(DomainError):
    def __init__(self) -> None:
        super().__init__("Требуется авторизация администратора")


class AdminRequiredError(DomainError):
    def __init__(self) -> None:
        super().__init__("Удалять заявки может только администратор")


class RateLimitedError(DomainError):
    def __init__(self) -> None:
        super().__init__("Слишком много попыток. Повторите позже.")
