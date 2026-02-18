"""
Типы данных для приложения.
"""

from typing import Literal
from typing import TypedDict

import pandas as pd


class PeakHourData(TypedDict):
    """Данные о пиковом часе."""

    mean: dict[str, int | float]
    p90_pct: dict[str, int | float]


class MinMaxStats(TypedDict):
    """Мин/макс статистика."""

    min: float
    max: float


class AggregatedStats(TypedDict):
    """Статистика по интенсивности."""

    metric_name: MinMaxStats
    metric_p90: MinMaxStats


class SessionState(TypedDict, total=False):
    """Тип для session_state Streamlit."""

    ROW_DATAFRAME: pd.DataFrame | None
    ROW_DATA_FILENAME: str
    FILTERED_DATAFRAME: pd.DataFrame | None
    AGGREGATED_DATAFRAME: pd.DataFrame | None
    NOT_SUITABLE_DAYS: list[str]
    REMOVE_WEEKENDS_ENABLED: bool
    REMOVED_OPERATION_CODES: list[str]
    REMOVED_DAYS: list[str]
    EXCLUDE_ALL_ENABLED: bool
    prev_exclude_all_outside_range: bool
    AGGREGATED_BY_HOUR_AND_OPERATION: pd.DataFrame | None


AggregationMethod = Literal["mean", "p90"]
