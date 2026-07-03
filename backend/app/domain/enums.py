"""Доменные перечисления: статус и приоритет заявки.

Слой домена не зависит от фреймворков (FastAPI/SQLAlchemy/Pydantic).
"""

import enum


class TicketStatus(str, enum.Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class TicketPriority(str, enum.Enum):
    low = "low"
    normal = "normal"
    high = "high"


# Смысловой ранг приоритета (low < normal < high) — для сортировки.
PRIORITY_ORDER: dict[TicketPriority, int] = {
    TicketPriority.low: 0,
    TicketPriority.normal: 1,
    TicketPriority.high: 2,
}
