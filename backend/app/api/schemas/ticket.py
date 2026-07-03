"""Pydantic-схемы (DTO) для заявок — граница API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from ...domain.enums import TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    """Тело запроса на создание заявки.

    title — обязательное, 3..120 символов.
    description — необязательное, до 1000 символов.
    priority — необязательное, по умолчанию normal.
    Статус при создании всегда new и клиентом не задаётся.
    """

    title: str = Field(..., min_length=3, max_length=120)
    description: str | None = Field(None, max_length=1000)
    priority: TicketPriority = TicketPriority.normal


class TicketUpdate(BaseModel):
    """Частичное обновление заявки (title/description/priority)."""

    title: str | None = Field(None, min_length=3, max_length=120)
    description: str | None = Field(None, max_length=1000)
    priority: TicketPriority | None = None


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime


class TicketListOut(BaseModel):
    items: list[TicketOut]
    total: int
    page: int
    page_size: int
    pages: int
