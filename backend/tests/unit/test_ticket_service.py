"""Юнит-тесты бизнес-правил TicketService.

Используется фейковый репозиторий в памяти (реализация порта
``AbstractTicketRepository``) — благодаря инверсии зависимостей сервис
тестируется без БД и SQLAlchemy.
"""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from app.application.ports import AbstractTicketRepository, TicketQuery
from app.application.ticket_service import TicketService
from app.domain.entities import Ticket
from app.domain.enums import TicketPriority, TicketStatus
from app.domain.exceptions import (
    NoFieldsToUpdateError,
    TicketClosedError,
    TicketNotFoundError,
)


class FakeTicketRepository(AbstractTicketRepository):
    def __init__(self) -> None:
        self._items: dict[int, Ticket] = {}
        self._seq = 0

    def add(self, ticket: Ticket) -> Ticket:
        self._seq += 1
        now = datetime.now(UTC)
        stored = replace(ticket, id=self._seq, created_at=now, updated_at=now)
        self._items[self._seq] = stored
        return replace(stored)

    def get(self, ticket_id: int) -> Ticket | None:
        found = self._items.get(ticket_id)
        return replace(found) if found is not None else None

    def update(self, ticket: Ticket) -> Ticket:
        stored = replace(ticket, updated_at=datetime.now(UTC))
        self._items[ticket.id] = stored
        return replace(stored)

    def delete(self, ticket: Ticket) -> None:
        self._items.pop(ticket.id, None)

    def list(self, query: TicketQuery) -> tuple[list[Ticket], int]:
        items = [replace(t) for t in self._items.values()]
        return items, len(items)


@pytest.fixture
def service() -> TicketService:
    return TicketService(FakeTicketRepository())


def make(service: TicketService, **kwargs) -> Ticket:
    params = {
        "title": "Заявка",
        "description": None,
        "priority": TicketPriority.normal,
        **kwargs,
    }
    return service.create(**params)


def test_create_sets_defaults(service):
    ticket = make(service)
    assert ticket.id is not None
    assert ticket.status == TicketStatus.new
    assert ticket.created_at is not None


def test_get_missing_raises_not_found(service):
    with pytest.raises(TicketNotFoundError):
        service.get(123)


def test_list_returns_items_and_total(service):
    make(service)
    make(service)
    items, total = service.list(TicketQuery())
    assert total == 2
    assert len(items) == 2


def test_update_changes_fields(service):
    ticket = make(service, priority=TicketPriority.low)
    updated = service.update(
        ticket.id, {"title": "Обновлено", "priority": TicketPriority.high}
    )
    assert updated.title == "Обновлено"
    assert updated.priority == TicketPriority.high


def test_update_without_fields_raises(service):
    ticket = make(service)
    with pytest.raises(NoFieldsToUpdateError):
        service.update(ticket.id, {})


def test_update_done_ticket_raises(service):
    ticket = make(service)
    service.change_status(ticket.id, TicketStatus.done)
    with pytest.raises(TicketClosedError):
        service.update(ticket.id, {"title": "Нельзя"})


def test_change_status_moves_forward(service):
    ticket = make(service)
    updated = service.change_status(ticket.id, TicketStatus.in_progress)
    assert updated.status == TicketStatus.in_progress


def test_change_status_done_to_done_is_allowed(service):
    ticket = make(service)
    service.change_status(ticket.id, TicketStatus.done)
    again = service.change_status(ticket.id, TicketStatus.done)
    assert again.status == TicketStatus.done


def test_change_status_out_of_done_raises(service):
    ticket = make(service)
    service.change_status(ticket.id, TicketStatus.done)
    with pytest.raises(TicketClosedError):
        service.change_status(ticket.id, TicketStatus.new)


def test_delete_removes_ticket(service):
    ticket = make(service)
    service.delete(ticket.id)
    with pytest.raises(TicketNotFoundError):
        service.get(ticket.id)


def test_delete_done_ticket_raises(service):
    ticket = make(service)
    service.change_status(ticket.id, TicketStatus.done)
    with pytest.raises(TicketClosedError):
        service.delete(ticket.id)
