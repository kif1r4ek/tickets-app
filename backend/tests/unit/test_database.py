"""Юнит-тест провайдера сессии БД."""

from sqlalchemy.orm import Session

from app.infrastructure.database import get_db


def test_get_db_yields_session_and_closes():
    gen = get_db()
    db = next(gen)
    assert isinstance(db, Session)
    # Завершение генератора закрывает сессию (блок finally).
    gen.close()
