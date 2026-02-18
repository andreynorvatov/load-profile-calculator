# Profile Calc — Расчёт профиля нагрузочного тестирования

Streamlit-приложение для расчёта профиля нагрузочного тестирования (НТ) на основе статистики вызовов API.

## Возможности

- 📊 **Агрегация данных** по часам и дням с расчётом среднего и 90-го перцентиля
- 🔍 **Фильтрация** — исключение выходных, отдельных операций и дней
- 📈 **Визуализация** — интерактивные графики на Plotly
- 🎯 **Определение пик-часа** — анализ по операциям и эндпоинтам
- 📤 **Экспорт** — выгрузка агрегированных данных в CSV

## Быстрый старт

### Установка зависимостей

```bash
# Через uv (рекомендуется)
uv sync

# Или через pip
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Запуск приложения

```bash
# Через uv
uv run streamlit run web/app.py

# Или напрямую
streamlit run web/app.py
```

### Запуск тестов

```bash
uv run pytest
```

### Линтинг и форматирование

```bash
# Проверка кода
uv run ruff check .

# Форматирование
uv run ruff format .
```

## Структура проекта

```
profile_calc/
├── src/                          # Исходный код ядра
│   ├── core/                     # Бизнес-логика
│   │   ├── reader.py             # Чтение CSV
│   │   ├── aggregation.py        # Агрегация данных
│   │   └── filtering.py          # Фильтрация
│   ├── utils/                    # Утилиты
│   │   └── validators.py         # Валидация
│   ├── config.py                 # Константы
│   └── types.py                  # Типы данных
│
├── web/                          # Web-интерфейс
│   ├── app.py                    # Главное приложение
│   └── components/               # UI компоненты
│       ├── sidebar.py            # Sidebar с фильтрами
│       ├── charts.py             # Графики
│       └── metrics.py            # Метрики
│
├── pages/                        # Страницы Streamlit
│   ├── data_upload.py            # Загрузка данных
│   ├── choice_of_days.py         # Выбор дней
│   └── peak_hour_definition.py   # Определение пик-часа
│
├── scripts/                      # Скрипты
│   └── generate_fake_data.py     # Генерация тестовых данных
│
├── tests/                        # Тесты
│   ├── conftest.py               # Фикстуры
│   ├── test_aggregation.py
│   ├── test_filtering.py
│   └── ...
│
└── docs/                         # Документация
    └── architecture.md           # Архитектура приложения
```

## Формат входных данных

CSV файл с колонками:

| Колонка | Тип | Описание |
|---------|-----|----------|
| `OPERATION_CODE` | string | Эндпоинт API (например, `/api/v1/products`) |
| `OPERATION_COUNT` | int | Количество вызовов в указанный час |
| `DATE` | string | Дата в формате `DD.MM.YYYY` |
| `HOUR` | int | Час (0-23) |

### Пример

```csv
OPERATION_CODE,OPERATION_COUNT,DATE,HOUR
/api/v1/products,150,10.02.2026,10
/api/v1/orders,80,10.02.2026,11
/api/v1/products,200,11.02.2026,10
```

## Генерация тестовых данных

```bash
uv run python scripts/generate_fake_data.py
```

Сгенерированный файл появится в `artifacts/generated_stats.csv`.

## Документация

- [Архитектура приложения](docs/architecture.md) — подробное описание структуры и слоёв

## Технологии

- **Python:** 3.14+
- **Package manager:** uv
- **Основные библиотеки:**
  - `pandas` — работа с данными
  - `streamlit` — веб-интерфейс
  - `plotly` — интерактивные графики
  - `pyarrow` — оптимизированное хранение

## Расширение

### Добавление новой страницы

1. Создайте файл в `pages/your_page.py`
2. Зарегистрируйте страницу в `web/app.py`

### Добавление новой метрики

1. Добавьте константу в `src/config.py`
2. Реализуйте логику в `src/core/aggregation.py`
3. Добавьте отображение в `web/components/metrics.py`

Подробнее в [документации по архитектуре](docs/architecture.md).

## Лицензия

MIT
