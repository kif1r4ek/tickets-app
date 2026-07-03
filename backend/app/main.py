"""Точка входа FastAPI: сборка приложения из слоёв.

Ответственность файла минимальна — сконфигурировать логирование, создать
приложение, подключить middleware, CORS, роутеры и обработчики ошибок.
Бизнес-логика живёт в `application`.
"""

import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from .api.errors import register_error_handlers
from .api.routers import auth, health, tickets
from .core.config import settings
from .core.logging import configure_logging
from .infrastructure.database import Base, engine

configure_logging(settings.log_level)
logger = logging.getLogger("app.access")

# Для тестового задания достаточно create_all (в проде — Alembic-миграции).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Учёт внутренних заявок",
    description="Тестовое задание: FastAPI + React + SQLite (Clean Architecture)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Проставляет request-id, логирует запрос и отдаёт id в заголовке ответа."""
    request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "%s %s -> %s",
        request.method,
        request.url.path,
        response.status_code,
        extra={"request_id": request_id},
    )
    return response


register_error_handlers(app)

app.include_router(tickets.router)
app.include_router(auth.router)
app.include_router(health.router)
