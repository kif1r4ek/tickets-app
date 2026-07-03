"""ORM-модель заявки (SQLAlchemy) — деталь инфраструктуры.

Отделена от доменной сущности (`domain.entities.Ticket`): преобразование
между ними живёт в репозитории. Enum'ы хранятся как строки (`native_enum=False`)
— переносимо и читаемо в SQLite.
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..domain.enums import TicketPriority, TicketStatus
from .database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class TicketModel(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Индексы под фильтрацию/сортировку списка (status, priority, created_at).
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, native_enum=False, length=20),
        nullable=False,
        default=TicketStatus.new,
        index=True,
    )
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority, native_enum=False, length=20),
        nullable=False,
        default=TicketPriority.normal,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
