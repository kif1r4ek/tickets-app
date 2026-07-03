"""Юнит-тесты доменного слоя: перечисления и исключения."""

from app.domain.enums import PRIORITY_ORDER, TicketPriority, TicketStatus
from app.domain.exceptions import (
    AdminRequiredError,
    AuthRequiredError,
    InvalidCredentialsError,
    NoFieldsToUpdateError,
    TicketClosedError,
    TicketNotFoundError,
)


def test_priority_order_ranks_low_to_high():
    assert (
        PRIORITY_ORDER[TicketPriority.low]
        < PRIORITY_ORDER[TicketPriority.normal]
        < PRIORITY_ORDER[TicketPriority.high]
    )


def test_status_values():
    assert TicketStatus.new.value == "new"
    assert TicketStatus.in_progress.value == "in_progress"
    assert TicketStatus.done.value == "done"


def test_ticket_not_found_error_carries_id():
    err = TicketNotFoundError(42)
    assert err.ticket_id == 42
    assert "42" in str(err)


def test_ticket_closed_error_carries_action():
    err = TicketClosedError(7, "удаление")
    assert err.ticket_id == 7
    assert err.action == "удаление"
    assert "удаление" in str(err)


def test_other_domain_errors_have_messages():
    for err in (
        NoFieldsToUpdateError(),
        InvalidCredentialsError(),
        AuthRequiredError(),
        AdminRequiredError(),
    ):
        assert str(err)
