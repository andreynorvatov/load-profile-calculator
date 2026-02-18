"""
Тесты для модуля фильтрации данных.
"""

import pandas as pd
import pytest

from src.core.filtering import remove_days
from src.core.filtering import remove_operation_codes
from src.core.filtering import remove_weekends


class TestRemoveWeekends:
    """Тесты для функции remove_weekends."""

    def test_remove_saturday_sunday(self, dataframe_with_weekend):
        """Тест удаления субботы и воскресенья."""
        result = remove_weekends(dataframe_with_weekend)

        # После удаления выходных должна остаться только запись от 2026-02-16 (понедельник)
        assert len(result) == 1
        assert result.iloc[0]["OPERATION_CODE"] == "C"

    def test_no_weekends(self, sample_dataframe):
        """Тест DataFrame без выходных."""
        result = remove_weekends(sample_dataframe)
        # Все даты в sample_dataframe - будние дни
        assert len(result) == len(sample_dataframe)

    def test_missing_date_column(self):
        """Тест отсутствия колонки DATE."""
        df = pd.DataFrame({"WRONG_COLUMN": [1, 2, 3]})
        with pytest.raises(KeyError, match="не найдена"):
            remove_weekends(df)

    def test_date_column_not_datetime(self):
        """Тест колонки DATE не datetime типа."""
        df = pd.DataFrame(
            {
                "DATE": ["2026-02-10", "2026-02-11"],
                "VALUE": [10, 20],
            }
        )
        with pytest.raises(TypeError, match="должна иметь тип datetime"):
            remove_weekends(df)


class TestRemoveOperationCodes:
    """Тесты для функции remove_operation_codes."""

    def test_remove_single_code(self, sample_dataframe):
        """Тест удаления одного кода операции."""
        result = remove_operation_codes(sample_dataframe, ["A"])

        # Должны остаться только операции B и C
        assert len(result) == 3
        assert "A" not in result["OPERATION_CODE"].values

    def test_remove_multiple_codes(self, sample_dataframe):
        """Тест удаления нескольких кодов операций."""
        result = remove_operation_codes(sample_dataframe, ["A", "B"])

        # Должна остаться только операция C
        assert len(result) == 1
        assert result.iloc[0]["OPERATION_CODE"] == "C"

    def test_empty_removal_list(self, sample_dataframe):
        """Тест пустого списка для удаления."""
        with pytest.raises(ValueError, match="не может быть пустым"):
            remove_operation_codes(sample_dataframe, [])

    def test_missing_code_column(self):
        """Тест отсутствия колонки OPERATION_CODE."""
        df = pd.DataFrame({"WRONG_COLUMN": [1, 2, 3]})
        with pytest.raises(KeyError, match="не найдена"):
            remove_operation_codes(df, ["A"])


class TestRemoveDays:
    """Тесты для функции remove_days."""

    def test_remove_single_day(self, sample_dataframe):
        """Тест удаления одного дня."""
        result = remove_days(
            sample_dataframe, [pd.Timestamp("2026-02-10")]
        )

        # Должны остаться записи от 2026-02-11 и 2026-02-12
        assert len(result) == 3

    def test_remove_multiple_days(self, sample_dataframe):
        """Тест удаления нескольких дней."""
        result = remove_days(
            sample_dataframe,
            [pd.Timestamp("2026-02-10"), pd.Timestamp("2026-02-11")],
        )

        # Должна остаться только запись от 2026-02-12
        assert len(result) == 1
        assert result.iloc[0]["OPERATION_CODE"] == "C"

    def test_remove_days_by_string(self, sample_dataframe):
        """Тест удаления дней по строке."""
        result = remove_days(sample_dataframe, ["2026-02-10"])

        assert len(result) == 3

    def test_empty_days_list(self, sample_dataframe):
        """Тест пустого списка дней."""
        with pytest.raises(ValueError, match="не может быть пустым"):
            remove_days(sample_dataframe, [])

    def test_missing_date_column(self):
        """Тест отсутствия колонки DATE."""
        df = pd.DataFrame({"WRONG_COLUMN": [1, 2, 3]})
        with pytest.raises(KeyError, match="не найдена"):
            remove_days(df, ["2026-02-10"])
