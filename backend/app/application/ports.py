"""Порты приложения — абстракции, от которых зависит бизнес-логика.

Благодаря им сервисы (`application`) не знают о конкретной БД: инфраструктура
реализует эти интерфейсы (принцип инверсии зависимостей, DIP).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

from ..domain.entities import Ticket
from ..domain.enums import TicketPriority, TicketStatus


@dataclass
class TicketQuery:
    """Параметры выборки списка заявок (вход сценария, а не деталь БД)."""

    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    search: str | None = None
    sort_by: Literal["created_at", "priority"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"
    page: int = 1
    page_size: int = 10


class AbstractTicketRepository(ABC):
    """Контракт хранилища заявок. Реализуется в слое инфраструктуры."""

    @abstractmethod
    def add(self, ticket: Ticket) -> Ticket: ...

    @abstractmethod
    def get(self, ticket_id: int) -> Ticket | None: ...

    @abstractmethod
    def update(self, ticket: Ticket) -> Ticket: ...

    @abstractmethod
    def delete(self, ticket: Ticket) -> None: ...

    @abstractmethod
    def list(self, query: TicketQuery) -> tuple[list[Ticket], int]: ...
