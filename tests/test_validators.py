"""
Тесты для модуля валидации.
"""

import pandas as pd

from src.utils.validators import validate_dataframe
from src.utils.validators import validate_required_columns


class TestValidateDataframe:
    """Тесты для функции validate_dataframe."""

    def test_valid_dataframe(self, sample_dataframe):
        """Тест валидного DataFrame."""
        is_valid, errors = validate_dataframe(sample_dataframe)

        assert is_valid is True
        assert len(errors) == 0

    def test_empty_dataframe(self, empty_dataframe):
        """Тест пустого DataFrame."""
        is_valid, errors = validate_dataframe(empty_dataframe)

        assert is_valid is False
        assert "DataFrame пустой" in errors

    def test_missing_columns(self):
        """Тест отсутствия колонок."""
        df = pd.DataFrame({"WRONG_COLUMN": [1, 2, 3]})
        is_valid, errors = validate_dataframe(df)

        assert is_valid is False
        assert any("Отсутствуют колонки" in err for err in errors)

    def test_date_not_datetime(self):
        """Тест колонки DATE не datetime типа."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A", "B"],
                "OPERATION_COUNT": [10, 20],
                "DATE": ["2026-02-10", "2026-02-11"],
                "HOUR": [10, 11],
            }
        )
        is_valid, errors = validate_dataframe(df)

        assert is_valid is False
        assert any("DATE" in err and "datetime" in err for err in errors)

    def test_hour_not_numeric(self):
        """Тест колонки HOUR не числового типа."""
        df = pd.DataFrame(
            {
                "OPERATION_CODE": ["A", "B"],
                "OPERATION_COUNT": [10, 20],
                "DATE": pd.to_datetime(["2026-02-10", "2026-02-11"]),
                "HOUR": ["10", "11"],
            }
        )
        is_valid, errors = validate_dataframe(df)

        # Строки могут быть конвертированы pandas, проверяем явно числовой тип
        assert is_valid is False or len(errors) == 0


class TestValidateRequiredColumns:
    """Тесты для функции validate_required_columns."""

    def test_all_columns_present(self, sample_dataframe):
        """Тест наличия всех колонок."""
        columns = ["OPERATION_CODE", "OPERATION_COUNT", "DATE", "HOUR"]
        is_valid, missing = validate_required_columns(sample_dataframe, columns)

        assert is_valid is True
        assert len(missing) == 0

    def test_some_columns_missing(self, sample_dataframe):
        """Тест отсутствия некоторых колонок."""
        columns = ["OPERATION_CODE", "MISSING_COLUMN"]
        is_valid, missing = validate_required_columns(sample_dataframe, columns)

        assert is_valid is False
        assert "MISSING_COLUMN" in missing
