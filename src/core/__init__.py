"""
Ядро бизнес-логики приложения.
"""

from src.core.aggregation import aggregate_by_hour_and_day
from src.core.aggregation import aggregate_by_hour_and_operation
from src.core.aggregation import get_aggregated_stats_from_pivot
from src.core.aggregation import get_days_with_peak_hour_outside_range
from src.core.aggregation import get_min_max_from_aggregated_stats
from src.core.aggregation import get_peak_hour
from src.core.filtering import remove_days
from src.core.filtering import remove_operation_codes
from src.core.filtering import remove_weekends
from src.core.reader import read_csv

__all__ = [
    "read_csv",
    "aggregate_by_hour_and_day",
    "aggregate_by_hour_and_operation",
    "get_peak_hour",
    "get_aggregated_stats_from_pivot",
    "get_min_max_from_aggregated_stats",
    "get_days_with_peak_hour_outside_range",
    "remove_weekends",
    "remove_operation_codes",
    "remove_days",
]
