# Dockerfile для Streamlit-приложения profile-calc
# Оптимизированный образ с правильной сборкой зависимостей для Linux

# ========== Этап 1: Сборка зависимостей ==========
FROM python:3.14-slim AS builder

WORKDIR /app

ENV DEBIAN_FRONTEND=noninteractive

# Установка системных зависимостей для компиляции пакетов
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Установка uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Копирование только pyproject.toml (не uv.lock для Linux-совместимости)
COPY pyproject.toml ./

# Создание виртуального окружения и установка зависимостей
# uv сам разрешит зависимости для Linux-платформы
RUN uv venv && \
    uv sync --no-dev

# ========== Этап 2: Финальный образ ==========
FROM python:3.14-slim

WORKDIR /app

# Переменные окружения
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=data \
    ARTIFACTS_DIR=artifacts \
    LOG_LEVEL=INFO \
    STREAMLIT_PORT=8501

# Установка runtime-зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Копирование виртуального окружения из builder
COPY --from=builder /app/.venv /app/.venv

# Копирование исходного кода
COPY main.py ./
COPY src/ ./src/
COPY pages/ ./pages/
COPY web/ ./web/

# Добавление venv в PATH
ENV PATH="/app/.venv/bin:$PATH"

# Создание директорий
RUN mkdir -p data artifacts

# Очистка
RUN rm -rf /root/.cache

# Порт Streamlit
EXPOSE 8501

# Запуск приложения
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]
