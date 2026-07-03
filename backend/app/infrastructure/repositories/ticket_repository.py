"""Репозиторий заявок — реализация порта `AbstractTicketRepository`.

Единственное место, где живут SQL-запросы и преобразование между
ORM-моделью (`TicketModel`) и доменной сущностью (`Ticket`).
"""

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from ...application.ports import AbstractTicketRepository, TicketQuery
from ...domain.entities import Ticket
from ...domain.enums import PRIORITY_ORDER
from ..models import TicketModel

# Порядок приоритетов для сортировки (low < normal < high) через SQL CASE.
_PRIORITY_RANK = case(
    *(
        (TicketModel.priority == priority, rank)
        for priority, rank in PRIORITY_ORDER.items()
    )
)


def _to_entity(model: TicketModel) -> Ticket:
    return Ticket(
        id=model.id,
        title=model.title,
        description=model.description,
        status=model.status,
        priority=model.priority,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class TicketRepository(AbstractTicketRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, ticket: Ticket) -> Ticket:
        model = TicketModel(
            title=ticket.title,
            description=ticket.description,
            status=ticket.status,
            priority=ticket.priority,
        )
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def get(self, ticket_id: int) -> Ticket | None:
        model = self._db.get(TicketModel, ticket_id)
        return _to_entity(model) if model is not None else None

    def update(self, ticket: Ticket) -> Ticket:
        model = self._db.get(TicketModel, ticket.id)
        if model is None:  # pragma: no cover - сервис уже проверил наличие
            raise ValueError(f"Заявка с id={ticket.id} не найдена")
        model.title = ticket.title
        model.description = ticket.description
        model.status = ticket.status
        model.priority = ticket.priority
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def delete(self, ticket: Ticket) -> None:
        model = self._db.get(TicketModel, ticket.id)
        if model is not None:
            self._db.delete(model)
            self._db.commit()

    def list(self, query: TicketQuery) -> tuple[list[Ticket], int]:
        stmt = select(TicketModel)

        if query.status is not None:
            stmt = stmt.where(TicketModel.status == query.status)
        if query.priority is not None:
            stmt = stmt.where(TicketModel.priority == query.priority)
        if query.search:
            pattern = f"%{query.search.strip()}%"
            stmt = stmt.where(
                or_(
                    TicketModel.title.ilike(pattern),
                    TicketModel.description.ilike(pattern),
                )
            )

        total = self._db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

        sort_col = _PRIORITY_RANK if query.sort_by == "priority" else TicketModel.created_at
        stmt = stmt.order_by(
            sort_col.desc() if query.sort_order == "desc" else sort_col.asc(),
            TicketModel.id.desc(),  # стабильный порядок при равных значениях
        )

        models = self._db.scalars(
            stmt.offset((query.page - 1) * query.page_size).limit(query.page_size)
        ).all()
        return [_to_entity(m) for m in models], total
