"""HTTP-роутер заявок: разбор запроса, вызов сервиса, формирование ответа.

Слой тонкий: никакой бизнес-логики и SQL — только преобразование DTO и
делегирование в `TicketService`.
"""

from typing import Literal

from fastapi import APIRouter, Depends, Query, status

from ...application.ports import TicketQuery
from ...application.ticket_service import TicketService
from ...domain.enums import TicketPriority, TicketStatus
from ..dependencies import get_ticket_service, require_admin
from ..schemas.ticket import (
    TicketCreate,
    TicketListOut,
    TicketOut,
    TicketStatusUpdate,
    TicketUpdate,
)

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    service: TicketService = Depends(get_ticket_service),
) -> TicketOut:
    ticket = service.create(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
    )
    return TicketOut.model_validate(ticket)


@router.get("", response_model=TicketListOut)
def list_tickets(
    service: TicketService = Depends(get_ticket_service),
    status_: TicketStatus | None = Query(None, alias="status"),
    priority: TicketPriority | None = None,
    search: str | None = Query(None, max_length=200),
    sort_by: Literal["created_at", "priority"] = "created_at",
    sort_order: Literal["asc", "desc"] = "desc",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
) -> TicketListOut:
    """Список заявок: фильтрация, поиск, сортировка и пагинация — на backend."""
    items, total = service.list(
        TicketQuery(
            status=status_,
            priority=priority,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            page_size=page_size,
        )
    )
    pages = max(1, -(-total // page_size))  # ceil
    return TicketListOut(
        items=[TicketOut.model_validate(t) for t in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
) -> TicketOut:
    return TicketOut.model_validate(service.get(ticket_id))


@router.patch("/{ticket_id}", response_model=TicketOut)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    service: TicketService = Depends(get_ticket_service),
) -> TicketOut:
    ticket = service.update(ticket_id, payload.model_dump(exclude_unset=True))
    return TicketOut.model_validate(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketOut)
def change_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    service: TicketService = Depends(get_ticket_service),
) -> TicketOut:
    ticket = service.change_status(ticket_id, payload.status)
    return TicketOut.model_validate(ticket)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
    _admin: str = Depends(require_admin),
) -> None:
    service.delete(ticket_id)
