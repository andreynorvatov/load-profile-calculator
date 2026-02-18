# Архитектура приложения profile_calc

## Обзор

**profile_calc** — Streamlit-приложение для расчёта профиля нагрузочного тестирования (НТ) на основе статистики вызовов API.

## Структура проекта

```
profile_calc/
├── main.py                          # Точка входа (legacy, используется web/app.py)
├── pyproject.toml                   # Зависимости и конфигурация
├── pytest.ini                       # Конфигурация pytest
├── ruff.toml                        # Конфигурация линтера Ruff
├── .env.example                     # Шаблон переменных окружения
│
├── src/                             # Исходный код ядра
│   ├── __init__.py
│   ├── config.py                    # Константы и конфигурация
│   ├── types.py                     # Типы данных (TypedDict)
│   │
│   ├── core/                        # Бизнес-логика
│   │   ├── __init__.py
│   │   ├── reader.py                # Чтение CSV данных
│   │   ├── aggregation.py           # Агрегация и статистики
│   │   └── filtering.py             # Фильтрация данных
│   │
│   └── utils/                       # Утилиты
│       ├── __init__.py
│       └── validators.py            # Валидация DataFrame
│
├── web/                             # Web-интерфейс
│   ├── __init__.py
│   ├── app.py                       # Главное приложение Streamlit
│   └── components/                  # UI компоненты
│       ├── __init__.py
│       ├── sidebar.py               # Компоненты sidebar
│       ├── charts.py                # Графики Plotly
│       └── metrics.py               # Карточки метрик
│
├── pages/                           # Страницы Streamlit
│   ├── __init__.py
│   ├── data_upload.py               # Страница загрузки данных
│   ├── choice_of_days.py            # Страница выбора дней
│   ├── peak_hour_definition.py      # Страница определения пик-часа
│   └── info.py                      # Страница информации
│
├── scripts/                         # Скрипты
│   ├── __init__.py
│   └── generate_fake_data.py        # Генерация тестовых данных
│
├── tests/                           # Тесты
│   ├── __init__.py
│   ├── conftest.py                  # Фикстуры pytest
│   ├── test_aggregation.py
│   ├── test_filtering.py
│   ├── test_reader.py
│   └── test_validators.py
│
├── data/                            # Примеры данных
├── artifacts/                       # Артефакты (игнорируется git)
└── docs/                            # Документация
    └── architecture.md
```

## Слои архитектуры

### 1. Core Layer (`src/core/`)

Бизнес-логика приложения, не зависящая от UI:

- **reader.py** — чтение и парсинг CSV файлов
- **aggregation.py** — агрегация данных, расчёт статистик (среднее, перцентили)
- **filtering.py** — фильтрация данных (удаление выходных, операций, дней)

### 2. Utils Layer (`src/utils/`)

Вспомогательные функции:

- **validators.py** — валидация структуры DataFrame

### 3. Configuration (`src/config.py`)

Централизованное хранение констант:

- Типы данных колонок
- Обязательные колонки
- Названия метрик
- Настройки Streamlit

### 4. Types (`src/types.py`)

Строгая типизация:

- `PeakHourData` — данные о пиковом часе
- `MinMaxStats` — мин/макс статистика
- `SessionState` — структура session_state
- `AggregationMethod` — методы агрегации

### 5. Web Layer (`web/`)

Streamlit-интерфейс:

- **app.py** — точка входа, навигация
- **components/** — переиспользуемые UI компоненты

### 6. Pages Layer (`pages/`)

Страницы приложения:

- **data_upload.py** — загрузка и фильтрация данных
- **choice_of_days.py** — агрегация, выбор дней, графики
- **peak_hour_definition.py** — анализ по операциям

### 7. Tests (`tests/`)

Модульные тесты:

- **conftest.py** — общие фикстуры
- **test_*.py** — тесты для каждого модуля

## Поток данных

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  CSV файл   │ ──► │  src/core/   │ ──► │  DataFrame  │
│  (загрузка) │     │   reader.py  │     │  (сырые)    │
└─────────────┘     └──────────────┘     └─────────────┘
                                              │
                                              ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Session    │ ◄── │  src/core/   │ ◄── │  DataFrame  │
│   State     │     │  filtering.py│     │ (filtered)  │
└─────────────┘     └──────────────┘     └─────────────┘
                                              │
                                              ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Графики   │ ◄── │  src/core/   │ ◄── │  DataFrame  │
│   (Plotly)  │     │ aggregation  │     │(aggregated) │
└─────────────┘     └──────────────┘     └─────────────┘
```

## Session State

Приложение использует `st.session_state` для хранения:

| Ключ | Тип | Описание |
|------|-----|----------|
| `ROW_DATAFRAME` | `pd.DataFrame \| None` | Оригинальные данные |
| `ROW_DATA_FILENAME` | `str` | Имя загруженного файла |
| `FILTERED_DATAFRAME` | `pd.DataFrame \| None` | Данные после фильтров |
| `AGGREGATED_DATAFRAME` | `pd.DataFrame \| None` | Агрегированные данные |
| `NOT_SUITABLE_DAYS` | `list[str]` | Исключённые дни |
| `REMOVE_WEEKENDS_ENABLED` | `bool` | Флаг удаления выходных |
| `REMOVED_OPERATION_CODES` | `list[str]` | Удалённые коды операций |
| `REMOVED_DAYS` | `list[str]` | Удалённые дни |
| `EXCLUDE_ALL_ENABLED` | `bool` | Авто-исключение дней |

## Запуск

### Через uv (рекомендуется)

```bash
uv run streamlit run web/app.py
```

### Через venv

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
streamlit run web/app.py
```

## Тестирование

```bash
# Запуск всех тестов
uv run pytest

# Запуск с покрытием
uv run pytest --cov=src

# Запуск конкретного теста
uv run pytest tests/test_aggregation.py -v
```

## Линтинг

```bash
# Проверка кода
uv run ruff check .

# Форматирование
uv run ruff format .
```

## Расширение

### Добавление новой страницы

1. Создайте файл в `pages/your_page.py`
2. Добавьте регистрацию в `web/app.py`

### Добавление новой метрики

1. Добавьте константу в `src/config.py`
2. Реализуйте логику в `src/core/aggregation.py`
3. Добавьте отображение в `web/components/metrics.py`

### Добавление нового фильтра

1. Реализуйте функцию в `src/core/filtering.py`
2. Добавьте UI в `pages/data_upload.py` или `web/components/sidebar.py`
3. Обновите `apply_filters()` для применения нового фильтра
