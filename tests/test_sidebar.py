"""
Тесты для компонентов sidebar.
"""

import pandas as pd

from web.components.sidebar import get_unique_dates
from web.components.sidebar import get_unique_operation_codes
from web.components.sidebar import get_weekdays_only


class TestGetUniqueOperationCodes:
    """Тесты для функции get_unique_operation_codes."""

    def test_unique_codes_sorted(self):
        """Тест сортировки уникальных кодов."""
        df = pd.DataFrame({"OPERATION_CODE": ["C", "A", "B", "A", "C"]})
        result = get_unique_operation_codes(df)
        assert result == ["A", "B", "C"]

    def test_empty_dataframe(self):
        """Тест пустого DataFrame."""
        df = pd.DataFrame()
        result = get_unique_operation_codes(df)
        assert result == []

    def test_missing_column(self):
        """Тест отсутствия колонки OPERATION_CODE."""
        df = pd.DataFrame({"OTHER_COLUMN": ["A", "B"]})
        result = get_unique_operation_codes(df)
        assert result == []

    def test_with_nulls(self):
        """Тест с null значениями."""
        df = pd.DataFrame({"OPERATION_CODE": ["A", None, "B", None]})
        result = get_unique_operation_codes(df)
        assert result == ["A", "B"]


class TestGetUniqueDates:
    """Тесты для функции get_unique_dates."""

    def test_unique_dates_sorted(self):
        """Тест сортировки уникальных дат."""
        df = pd.DataFrame(
            {
                "DATE": pd.to_datetime(
                    ["2026-02-12", "2026-02-10", "2026-02-11", "2026-02-10"]
                )
            }
        )
        result = get_unique_dates(df)
        assert result == ["2026-02-10", "2026-02-11", "2026-02-12"]

    def test_empty_dataframe(self):
        """Тест пустого DataFrame."""
        df = pd.DataFrame()
        result = get_unique_dates(df)
        assert result == []

    def test_missing_column(self):
        """Тест отсутствия колонки DATE."""
        df = pd.DataFrame({"OTHER_COLUMN": ["2026-02-10"]})
        result = get_unique_dates(df)
        assert result == []

    def test_with_nulls(self):
        """Тест с null значениями."""
        df = pd.DataFrame({"DATE": pd.to_datetime(["2026-02-10", None, "2026-02-11"])})
        result = get_unique_dates(df)
        assert result == ["2026-02-10", "2026-02-11"]


class TestGetWeekdaysOnly:
    """Тесты для функции get_weekdays_only."""

    def test_filter_weekends(self):
        """Тест фильтрации выходных."""
        # 2026-02-14 = суббота, 2026-02-15 = воскресенье, 2026-02-16 = понедельник
        dates = ["2026-02-14", "2026-02-15", "2026-02-16"]
        result = get_weekdays_only(dates)
        assert result == ["2026-02-16"]

    def test_all_weekdays(self):
        """Тест списка только с будними днями."""
        # 2026-02-09 = понедельник, 2026-02-10 = вторник
        dates = ["2026-02-09", "2026-02-10"]
        result = get_weekdays_only(dates)
        assert result == ["2026-02-09", "2026-02-10"]

    def test_all_weekends(self):
        """Тест списка только с выходными днями."""
        # 2026-02-14 = суббота, 2026-02-15 = воскресенье
        dates = ["2026-02-14", "2026-02-15"]
        result = get_weekdays_only(dates)
        assert result == []

    def test_empty_list(self):
        """Тест пустого списка."""
        result = get_weekdays_only([])
        assert result == []
