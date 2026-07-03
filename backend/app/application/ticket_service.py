"""Сценарии работы с заявками (use cases).

Здесь сосредоточены бизнес-правила. Слой зависит только от абстракций
(доменная сущность + порт репозитория) — ни FastAPI, ни SQLAlchemy.
"""

from ..domain.entities import Ticket
from ..domain.enums import TicketPriority, TicketStatus
from ..domain.exceptions import (
    NoFieldsToUpdateError,
    TicketClosedError,
    TicketNotFoundError,
)
from .ports import AbstractTicketRepository, TicketQuery


class TicketService:
    def __init__(self, tickets: AbstractTicketRepository) -> None:
        self._tickets = tickets

    def create(
        self,
        *,
        title: str,
        description: str | None,
        priority: TicketPriority,
    ) -> Ticket:
        # Статус при создании всегда new, клиентом не задаётся.
        ticket = Ticket(
            title=title,
            description=description,
            priority=priority,
            status=TicketStatus.new,
        )
        return self._tickets.add(ticket)

    def get(self, ticket_id: int) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    def list(self, query: TicketQuery) -> tuple[list[Ticket], int]:
        return self._tickets.list(query)

    def update(self, ticket_id: int, fields: dict) -> Ticket:
        ticket = self.get(ticket_id)
        # Бизнес-правило: заявку в done нельзя редактировать.
        if ticket.status == TicketStatus.done:
            raise TicketClosedError(ticket_id, "редактирование")
        if not fields:
            raise NoFieldsToUpdateError()
        for field, value in fields.items():
            setattr(ticket, field, value)
        return self._tickets.update(ticket)

    def change_status(self, ticket_id: int, new_status: TicketStatus) -> Ticket:
        ticket = self.get(ticket_id)
        # Бизнес-правило: из done нельзя вернуться в другой статус.
        if ticket.status == TicketStatus.done and new_status != TicketStatus.done:
            raise TicketClosedError(ticket_id, "перевод обратно в другой статус")
        ticket.status = new_status
        return self._tickets.update(ticket)

    def delete(self, ticket_id: int) -> None:
        ticket = self.get(ticket_id)
        # Бизнес-правило: заявку в done нельзя удалять (даже админу).
        if ticket.status == TicketStatus.done:
            raise TicketClosedError(ticket_id, "удаление")
        self._tickets.delete(ticket)
