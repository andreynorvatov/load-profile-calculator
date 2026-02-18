"""
Фикстуры для тестов.
"""

import pandas as pd
import pytest


@pytest.fixture
def sample_dataframe() -> pd.DataFrame:
    """Создает тестовый DataFrame с данными."""
    return pd.DataFrame(
        {
            "OPERATION_CODE": ["A", "B", "A", "B", "C"],
            "OPERATION_COUNT": [10, 20, 30, 40, 50],
            "DATE": pd.to_datetime(
                ["2026-02-10", "2026-02-10", "2026-02-11", "2026-02-11", "2026-02-12"]
            ),
            "HOUR": [10, 10, 11, 11, 12],
        }
    )


@pytest.fixture
def dataframe_with_weekend() -> pd.DataFrame:
    """Создает DataFrame с выходными днями."""
    return pd.DataFrame(
        {
            "OPERATION_CODE": ["A", "B", "C"],
            "OPERATION_COUNT": [10, 20, 30],
            "DATE": pd.to_datetime(["2026-02-14", "2026-02-15", "2026-02-16"]),
            # суббота, воскресенье, понедельник
            "HOUR": [10, 11, 12],
        }
    )


@pytest.fixture
def empty_dataframe() -> pd.DataFrame:
    """Пустой DataFrame."""
    return pd.DataFrame()
