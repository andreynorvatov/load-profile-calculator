"""
Конфигурация приложения и константы.
"""

from pathlib import Path

# Базовая директория проекта
BASE_DIR = Path(__file__).parent.parent

# Директории
DATA_DIR = BASE_DIR / "data"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
DOCS_DIR = BASE_DIR / "doc"

# Диапазон часов (0-23)
ALL_HOURS = range(24)

# Оптимизированные типы данных для колонок
COLUMN_DTYPES: dict[str, str] = {
    "OPERATION_CODE": "string",
    "OPERATION_COUNT": "float32",
    "HOUR": "int8",
}

# Обязательные колонки в данных
REQUIRED_COLUMNS = ["OPERATION_CODE", "OPERATION_COUNT", "DATE", "HOUR"]

# Статистические колонки в агрегированных данных
STAT_COLUMNS = ["Ср.знач", "90%"]

# Названия метрик для отчётов
METRIC_PEAK_HOUR = "Пик-час дня"
METRIC_MEAN_HOUR = "Интенсивность в итоговый пик-час (ср.знач.)"
METRIC_P90_HOUR = "Интенсивность в итоговый пик-час (90 персентиль)"
METRIC_DEVIATION_MEAN = "Отклонение пик-часа дня от общего пик-часа (ср.знач)"
METRIC_DEVIATION_P90 = "Отклонение пик-часа дня от общего пик-часа (90 персентиль)"

# Настройки Streamlit
PAGE_TITLE = "Расчет профиля НТ"
PAGE_ICON = ":material/bar_chart:"
PAGE_LAYOUT = "wide"

# Методы агрегации
AGGREGATION_METHODS = ["mean", "p90"]

# Дни недели (понедельник=0, воскресенье=6)
WEEKDAY_NAMES = {
    0: "Понедельник",
    1: "Вторник",
    2: "Среда",
    3: "Четверг",
    4: "Пятница",
    5: "Суббота",
    6: "Воскресенье",
}

WEEKEND_DAYS = {5, 6}  # Суббота и воскресенье
