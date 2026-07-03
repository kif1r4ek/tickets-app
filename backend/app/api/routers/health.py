"""Health-check для мониторинга и Docker healthcheck.

Проверяет доступность БД; при недоступности отвечает 503.
"""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..dependencies import get_db

router = APIRouter(tags=["service"])


@router.get("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=503, content={"status": "error", "database": "down"}
        )
    return {"status": "ok", "database": "ok"}
