"""Доменная сущность заявки.

Чистый объект предметной области, не зависящий от SQLAlchemy/Pydantic.
Именно с ним работает бизнес-логика (`application`); инфраструктура
преобразует его в ORM-модель и обратно.
"""

from dataclasses import dataclass
from datetime import datetime

from .enums import TicketPriority, TicketStatus


@dataclass
class Ticket:
    title: str
    description: str | None
    status: TicketStatus
    priority: TicketPriority
    id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
