# Backend: FastAPI + Uvicorn (двухэтапная сборка)

# --- Этап 1: сборка зависимостей в изолированный venv ---
FROM python:3.14-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Ставим зависимости в отдельный venv — его целиком заберёт runtime-этап.
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Этап 2: лёгкий runtime без инструментов сборки ---
FROM python:3.14-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Забираем готовое окружение и только код приложения (без тестов и кеша).
COPY --from=builder /opt/venv /opt/venv
COPY app ./app

# Непривилегированный пользователь + каталог для файла БД SQLite (том compose).
RUN mkdir -p /app/data \
    && addgroup --system app \
    && adduser --system --ingroup app --home /app app \
    && chown -R app:app /app
USER app

ENV DATABASE_URL=sqlite:////app/data/tickets.db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
