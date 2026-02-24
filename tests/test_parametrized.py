"""
Параметризованные тесты для граничных значений и различных комбинаций.
"""

import pandas as pd
import pytest

from src.config import ALL_HOURS
from src.core.aggregation import aggregate_by_hour_and_day
from src.core.aggregation import aggregate_by_hour_and_operation
from src.core.aggregation import get_days_with_peak_hour_outside_range
from src.core.aggregation import get_peak_hour
from src.core.filtering import remove_days
from src.core.filtering import remove_operation_codes
from src.core.filtering import remove_weekends


class TestAggregateByHourAndDayParametrized:
    """Параметризованные тесты для aggregate_by_hour_and_day."""

    @pytest.mark.parametrize(
        "data,expected_hours",
        [
            # Один час
            ([(10, 100, "2026-02-10")], [10]),
            # Несколько часов
            ([(10, 100, "2026-02-10"), (11, 200, "2026-02-10")], [10, 11]),
            # Все часы
            ([(h, 100, "2026-02-10") for h in range(24)], list(range(24))),
        ],
    )
    def test_different_hour_combinations(self, data, expected_hours):
        """Тест различных комбинаций часов."""
        df = pd.DataFrame(
            {
                "OPERATION_COUNT": [d[1] for d in data],
                "DATE": pd.to_datetime([d[2] for d in data]),
                "HOUR": [d[0] for d in data],
            }
        )

        result = aggregate_by_hour_and_day(df)

        # Все часы 0-23 должны присутствовать
        assert len(result) == 24
        assert list(result.index) == list(ALL_HOURS)

    @pytest.mark.parametrize(
        "dates,expected_days",
        [
            # Один день
            (["2026-02-10"], 1),
            # Несколько дней
            (["2026-02-10", "2026-02-11", "2026-02-12"], 3),
            # Дни с пропусками
            (["2026-02-10", "2026-02-15", "2026-02-20"], 3),
        ],
    )
    def test_different_date_combinations(self, dates, expected_days):
        """Тест различных комбинаций дат."""
        data = []
        for date in dates:
            for hour in range(24):
                data.append((hour, 100, date))

        df = pd.DataFrame(
            {
                "OPERATION_COUNT": [d[1] for d in data],
                "DATE": pd.to_datetime([d[2] for d in data]),
                "HOUR": [d[0] for d in data],
            }
        )

        result = aggregate_by_hour_and_day(df)

        # Проверяем количество колонок с датами
        date_cols = [c for c in result.columns if c not in ["Ср.знач", "90%"]]
        assert len(date_cols) == expected_days


class TestRemoveWeekendsParametrized:
    """Параметризованные тесты для remove_weekends."""

    @pytest.mark.parametrize(
        "date_str,should_keep",
        [
            ("2026-02-09", True),  # Понедельник
            ("2026-02-10", True),  # Вторник
            ("2026-02-11", True),  # Среда
            ("2026-02-12", True),  # Четверг
            ("2026-02-13", True),  # Пятница
            ("2026-02-14", False),  # Суббота
            ("2026-02-15", False),  # Воскресенье
            ("2026-02-16", True),  # Понедельник
        ],
    )
    def test_weekend_filtering_by_day(self, date_str, should_keep):
        """Тест фильтрации выходных для каждого дня недели."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A"],
                "OPERATION_COUNT": [100],
                "DATE": pd.to_datetime([date_str]),
                "HOUR": [10],
            }
        )

        result = remove_weekends(df)

        if should_keep:
            assert len(result) == 1
        else:
            assert len(result) == 0


class TestRemoveOperationCodesParametrized:
    """Параметризованные тесты для remove_operation_codes."""

    @pytest.mark.parametrize(
        "codes_to_remove,expected_remaining",
        [
            (["A"], ["B", "C"]),
            (["A", "B"], ["C"]),
            (["A", "B", "C"], []),
            ([], ["A", "B", "C"]),
        ],
    )
    def test_different_removal_combinations(self, codes_to_remove, expected_remaining):
        """Тест различных комбинаций удаления кодов."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A", "B", "C"],
                "OPERATION_COUNT": [10, 20, 30],
                "DATE": pd.to_datetime(["2026-02-10", "2026-02-10", "2026-02-10"]),
                "HOUR": [10, 10, 10],
            }
        )

        if codes_to_remove:
            result = remove_operation_codes(df, codes_to_remove)
            remaining = result["OPERATION_CODE"].tolist()
            assert sorted(remaining) == sorted(expected_remaining)
        else:
            with pytest.raises(ValueError):
                remove_operation_codes(df, codes_to_remove)


class TestRemoveDaysParametrized:
    """Параметризованные тесты для remove_days."""

    @pytest.mark.parametrize(
        "days_to_remove,expected_remaining",
        [
            (["2026-02-10"], 2),
            (["2026-02-10", "2026-02-11"], 1),
            (["2026-02-10", "2026-02-11", "2026-02-12"], 0),
            ([], 3),
        ],
    )
    def test_different_days_removal(self, days_to_remove, expected_remaining):
        """Тест различных комбинаций удаления дней."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A", "B", "C"],
                "OPERATION_COUNT": [10, 20, 30],
                "DATE": pd.to_datetime(["2026-02-10", "2026-02-11", "2026-02-12"]),
                "HOUR": [10, 10, 10],
            }
        )

        if days_to_remove:
            result = remove_days(df, days_to_remove)
            assert len(result) == expected_remaining
        else:
            with pytest.raises(ValueError):
                remove_days(df, days_to_remove)


class TestAggregateByHourAndOperationParametrized:
    """Параметризованные тесты для aggregate_by_hour_and_operation."""

    @pytest.mark.parametrize(
        "aggregation_method",
        ["mean", "p90"],
    )
    def test_different_aggregation_methods(self, aggregation_method):
        """Тест различных методов агрегации."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A", "A", "B", "B"],
                "OPERATION_COUNT": [10, 20, 30, 40],
                "DATE": pd.to_datetime(["2026-02-10", "2026-02-11", "2026-02-10", "2026-02-11"]),
                "HOUR": [10, 10, 10, 10],
            }
        )

        result = aggregate_by_hour_and_operation(
            df, aggregation=aggregation_method
        )

        assert len(result) == 24
        assert "A" in result.columns
        assert "B" in result.columns


class TestGetPeakHourParametrized:
    """Параметризованные тесты для get_peak_hour."""

    @pytest.mark.parametrize(
        "values,expected_peak_hour",
        [
            ([10, 20, 30, 40, 50], 4),  # Пик на индексе 4
            ([50, 40, 30, 20, 10], 0),  # Пик на индексе 0
            ([10, 50, 30, 20, 40], 1),  # Пик на индексе 1
        ],
    )
    def test_peak_hour_detection(self, values, expected_peak_hour):
        """Тест определения пикового часа."""
        df = pd.DataFrame(
            {
                "HOUR": list(range(5)),
                "Ср.знач": values,
                "90%": [v * 1.2 for v in values],
            }
        )
        df.set_index("HOUR", inplace=True)

        # Добавим остальные часы
        for h in range(5, 24):
            df.loc[h] = 0

        peak_data = get_peak_hour(df)

        assert peak_data["mean"]["hour"] == expected_peak_hour


class TestGetDaysWithPeakHourOutsideRange:
    """Тесты для get_days_with_peak_hour_outside_range."""

    @pytest.mark.parametrize(
        "min_val,max_val,expected_outside",
        [
            (49, 301, []),  # 50 в диапазоне (49, 301), 300 в диапазоне
            (49, 299, ["2026-02-11"]),  # 50 в диапазоне, 300 >= 299
            (51, 301, ["2026-02-10"]),  # 50 <= 51, 300 в диапазоне
            (51, 299, ["2026-02-10", "2026-02-11"]),  # 50 <= 51, 300 >= 299
        ],
    )
    def test_outside_range_detection(self, min_val, max_val, expected_outside):
        """Тест определения дней вне диапазона."""
        df = pd.DataFrame(
            {
                "2026-02-10": [50],
                "2026-02-11": [300],
                "Ср.знач": [100],
                "90%": [150],
            },
            index=["Интенсивность в итоговый пик-час (ср.знач.)"],
        )

        result = get_days_with_peak_hour_outside_range(df, min_val, max_val)
        assert sorted(result) == sorted(expected_outside)


class TestLargeDataset:
    """Тесты производительности на больших данных."""

    def test_aggregation_with_large_dataframe(self):
        """Тест агрегации на большом DataFrame."""
        # Генерируем 10000 записей
        n_records = 10000
        df = pd.DataFrame(
            {
                "OPERATION_CODE": [f"OP_{i % 100}" for i in range(n_records)],
                "OPERATION_COUNT": list(range(n_records)),
                "DATE": pd.date_range("2026-01-01", periods=n_records, freq="h"),
                "HOUR": [i % 24 for i in range(n_records)],
            }
        )

        result = aggregate_by_hour_and_day(df)

        assert len(result) == 24
        assert "Ср.знач" in result.columns
        assert "90%" in result.columns

    def test_filtering_with_large_dataframe(self):
        """Тест фильтрации на большом DataFrame."""
        n_records = 10000
        df = pd.DataFrame(
            {
                "OPERATION_CODE": [f"OP_{i % 100}" for i in range(n_records)],
                "OPERATION_COUNT": list(range(n_records)),
                "DATE": pd.date_range("2026-01-01", periods=n_records, freq="h"),
                "HOUR": [i % 24 for i in range(n_records)],
            }
        )

        result = remove_operation_codes(df, ["OP_0", "OP_1", "OP_2"])

        assert len(result) < n_records
        assert "OP_0" not in result["OPERATION_CODE"].values
        assert "OP_1" not in result["OPERATION_CODE"].values
        assert "OP_2" not in result["OPERATION_CODE"].values
