"""
Тесты для модуля агрегации данных.
"""

import pandas as pd
import pytest

from src.core.aggregation import aggregate_by_hour_and_day
from src.core.aggregation import aggregate_by_hour_and_operation
from src.core.aggregation import get_peak_hour


class TestAggregateByHourAndDay:
    """Тесты для функции aggregate_by_hour_and_day."""

    def test_basic_aggregation(self, sample_dataframe):
        """Тест базовой агрегации."""
        result = aggregate_by_hour_and_day(sample_dataframe)

        # Проверяем, что все часы присутствуют
        assert len(result) == 24
        assert 10 in result.index
        assert 11 in result.index
        assert 12 in result.index

        # Проверяем наличие статистических колонок
        assert "Ср.знач" in result.columns
        assert "90%" in result.columns

    def test_empty_dataframe(self, empty_dataframe):
        """Тест обработки пустого DataFrame."""
        with pytest.raises(ValueError, match="DataFrame пустой"):
            aggregate_by_hour_and_day(empty_dataframe)

    def test_missing_columns(self):
        """Тест отсутствия необходимых колонок."""
        df = pd.DataFrame({"WRONG_COLUMN": [1, 2, 3]})
        with pytest.raises(KeyError):
            aggregate_by_hour_and_day(df)

    def test_date_column_not_datetime(self):
        """Тест колонки DATE не datetime типа."""
        df = pd.DataFrame(
            {
                "OPERATION_COUNT": [10, 20],
                "DATE": ["2026-02-10", "2026-02-11"],
                "HOUR": [10, 11],
            }
        )
        with pytest.raises(TypeError, match="должна иметь тип datetime"):
            aggregate_by_hour_and_day(df)

    def test_summation_correct(self, sample_dataframe):
        """Тест корректности суммирования."""
        result = aggregate_by_hour_and_day(sample_dataframe)

        # Проверяем сумму для часа 10 (должно быть 10 + 20 = 30)
        # Но т.к. данные за разные дни, проверяем по датам
        assert result.loc[10, "2026-02-10"] == 30  # A=10 + B=20


class TestGetPeakHour:
    """Тесты для функции get_peak_hour."""

    def test_peak_hour_detection(self, sample_dataframe):
        """Тест определения пикового часа."""
        aggregated = aggregate_by_hour_and_day(sample_dataframe)
        peak_data = get_peak_hour(aggregated)

        assert "mean" in peak_data
        assert "90_pct" in peak_data
        assert "value" in peak_data["mean"]
        assert "hour" in peak_data["mean"]


class TestAggregateByHourAndOperation:
    """Тесты для функции aggregate_by_hour_and_operation."""

    def test_mean_aggregation(self, sample_dataframe):
        """Тест агрегации по среднему."""
        result = aggregate_by_hour_and_operation(
            sample_dataframe, aggregation="mean"
        )

        assert len(result) == 24
        assert "A" in result.columns
        assert "B" in result.columns
        assert "C" in result.columns

    def test_p90_aggregation(self, sample_dataframe):
        """Тест агрегации по 90-му перцентилю."""
        result = aggregate_by_hour_and_operation(
            sample_dataframe, aggregation="p90"
        )

        assert len(result) == 24

    def test_invalid_aggregation_method(self, sample_dataframe):
        """Тест невалидного метода агрегации."""
        with pytest.raises(ValueError, match="Недопустимый метод агрегации"):
            aggregate_by_hour_and_operation(sample_dataframe, aggregation="wrong")

    def test_empty_dataframe(self, empty_dataframe):
        """Тест пустого DataFrame."""
        with pytest.raises(ValueError, match="DataFrame пустой"):
            aggregate_by_hour_and_operation(empty_dataframe)
