"""Интеграционные тесты API: валидация, бизнес-правила, фильтры/поиск/сортировка/пагинация."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import login_rate_limiter
from app.infrastructure.database import Base, get_db
from app.main import app  # импорт main регистрирует ORM-модели в метаданных Base

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    # Ограничитель — общий на процесс; сбрасываем перед каждым тестом.
    login_rate_limiter.reset()
    yield


def make_ticket(**kwargs):
    payload = {"title": "Тестовая заявка", **kwargs}
    resp = client.post("/api/tickets", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


def admin_headers():
    resp = client.post(
        "/api/auth/login", json={"username": "admin", "password": "admin"}
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


# ---------- Создание и валидация ----------

def test_create_ticket_defaults():
    t = make_ticket()
    assert t["status"] == "new"
    assert t["priority"] == "normal"
    assert t["created_at"] and t["updated_at"]


def test_title_too_short_rejected():
    resp = client.post("/api/tickets", json={"title": "ab"})
    assert resp.status_code == 422


def test_title_too_long_rejected():
    resp = client.post("/api/tickets", json={"title": "x" * 121})
    assert resp.status_code == 422


def test_description_too_long_rejected():
    resp = client.post(
        "/api/tickets", json={"title": "Заявка", "description": "x" * 1001}
    )
    assert resp.status_code == 422


def test_invalid_priority_rejected():
    resp = client.post("/api/tickets", json={"title": "Заявка", "priority": "urgent"})
    assert resp.status_code == 422


# ---------- Бизнес-правила ----------

def test_done_ticket_cannot_be_edited():
    t = make_ticket()
    client.patch(f"/api/tickets/{t['id']}/status", json={"status": "done"})
    resp = client.patch(f"/api/tickets/{t['id']}", json={"title": "Новый заголовок"})
    assert resp.status_code == 409
    assert "done" in resp.json()["detail"]


def test_done_ticket_cannot_leave_done():
    t = make_ticket()
    client.patch(f"/api/tickets/{t['id']}/status", json={"status": "done"})
    resp = client.patch(f"/api/tickets/{t['id']}/status", json={"status": "new"})
    assert resp.status_code == 409


def test_done_ticket_cannot_be_deleted_even_by_admin():
    t = make_ticket()
    client.patch(f"/api/tickets/{t['id']}/status", json={"status": "done"})
    resp = client.delete(f"/api/tickets/{t['id']}", headers=admin_headers())
    assert resp.status_code == 409


def test_delete_requires_admin():
    t = make_ticket()
    resp = client.delete(f"/api/tickets/{t['id']}")
    assert resp.status_code == 401

    resp = client.delete(
        f"/api/tickets/{t['id']}", headers={"Authorization": "Bearer fake.token"}
    )
    assert resp.status_code == 403


def test_admin_can_delete():
    t = make_ticket()
    resp = client.delete(f"/api/tickets/{t['id']}", headers=admin_headers())
    assert resp.status_code == 204
    assert client.get(f"/api/tickets/{t['id']}").status_code == 404


def test_login_wrong_credentials():
    resp = client.post(
        "/api/auth/login", json={"username": "admin", "password": "wrong"}
    )
    assert resp.status_code == 401


# ---------- Список: фильтры, поиск, сортировка, пагинация ----------

def seed():
    a = make_ticket(title="Починить принтер", priority="high")
    b = make_ticket(title="Заказать бумагу", description="в офис на 3 этаж")
    c = make_ticket(title="Обновить сервер", priority="low")
    client.patch(f"/api/tickets/{c['id']}/status", json={"status": "in_progress"})
    return a, b, c


def test_filter_by_status():
    seed()
    resp = client.get("/api/tickets", params={"status": "in_progress"})
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Обновить сервер"


def test_filter_by_priority():
    seed()
    data = client.get("/api/tickets", params={"priority": "high"}).json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Починить принтер"


def test_search_in_title_and_description():
    seed()
    assert client.get("/api/tickets", params={"search": "принтер"}).json()["total"] == 1
    # поиск и по description
    assert client.get("/api/tickets", params={"search": "3 этаж"}).json()["total"] == 1


def test_sort_by_priority():
    seed()
    data = client.get(
        "/api/tickets", params={"sort_by": "priority", "sort_order": "desc"}
    ).json()
    priorities = [i["priority"] for i in data["items"]]
    assert priorities == ["high", "normal", "low"]


def test_pagination():
    for i in range(5):
        make_ticket(title=f"Заявка номер {i}")
    data = client.get("/api/tickets", params={"page": 2, "page_size": 2}).json()
    assert data["total"] == 5
    assert data["pages"] == 3
    assert len(data["items"]) == 2


def test_pagination_page_beyond_range_is_empty():
    make_ticket()
    data = client.get("/api/tickets", params={"page": 5, "page_size": 10}).json()
    assert data["total"] == 1
    assert data["items"] == []


def test_sort_by_created_at_asc():
    first = make_ticket(title="Первая заявка")
    second = make_ticket(title="Вторая заявка")
    data = client.get(
        "/api/tickets", params={"sort_by": "created_at", "sort_order": "asc"}
    ).json()
    assert [i["id"] for i in data["items"]] == [first["id"], second["id"]]


# ---------- Одиночные операции и коды ответов ----------

def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "database": "ok"}


def test_response_has_request_id_header():
    resp = client.get("/api/health", headers={"X-Request-ID": "test-req-123"})
    assert resp.headers["X-Request-ID"] == "test-req-123"


def test_login_rate_limited_after_too_many_attempts():
    # Первые попытки укладываются в лимит (по умолчанию 5), следующая — 429.
    for _ in range(5):
        client.post("/api/auth/login", json={"username": "admin", "password": "x"})
    resp = client.post(
        "/api/auth/login", json={"username": "admin", "password": "admin"}
    )
    assert resp.status_code == 429


def test_get_single_ticket():
    t = make_ticket(title="Одна заявка")
    resp = client.get(f"/api/tickets/{t['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == t["id"]


def test_get_missing_ticket_returns_404():
    resp = client.get("/api/tickets/9999")
    assert resp.status_code == 404
    assert "9999" in resp.json()["detail"]


def test_update_ticket_changes_fields():
    t = make_ticket(title="Старый заголовок", priority="low")
    resp = client.patch(
        f"/api/tickets/{t['id']}",
        json={"title": "Новый заголовок", "priority": "high"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "Новый заголовок"
    assert body["priority"] == "high"


def test_update_without_fields_returns_422():
    t = make_ticket()
    resp = client.patch(f"/api/tickets/{t['id']}", json={})
    assert resp.status_code == 422


def test_update_missing_ticket_returns_404():
    resp = client.patch("/api/tickets/9999", json={"title": "Что-нибудь"})
    assert resp.status_code == 404


def test_login_returns_bearer_token():
    resp = client.post(
        "/api/auth/login", json={"username": "admin", "password": "admin"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
