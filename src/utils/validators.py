"""
Валидация данных для приложения.
"""


import pandas as pd

from src.config import REQUIRED_COLUMNS


def validate_dataframe(df: pd.DataFrame) -> tuple[bool, list[str]]:
    """
    Проверяет корректность DataFrame для анализа.

    Args:
        df: DataFrame для проверки

    Returns:
        Кортеж (is_valid, список ошибок)
    """
    errors: list[str] = []

    if df.empty:
        errors.append("DataFrame пустой")
        return False, errors

    # Проверка наличия обязательных колонок
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        errors.append(f"Отсутствуют колонки: {missing_columns}")

    # Проверка типов данных
    if "DATE" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["DATE"]):
        errors.append("Колонка 'DATE' должна быть типа datetime")

    if "HOUR" in df.columns and not pd.api.types.is_numeric_dtype(df["HOUR"]):
        errors.append("Колонка 'HOUR' должна быть числовой")

    if "OPERATION_COUNT" in df.columns and not pd.api.types.is_numeric_dtype(
        df["OPERATION_COUNT"]
    ):
        errors.append("Колонка 'OPERATION_COUNT' должна быть числовой")

    return len(errors) == 0, errors


def validate_required_columns(
    df: pd.DataFrame, columns: list[str]
) -> tuple[bool, list[str]]:
    """
    Проверяет наличие указанных колонок в DataFrame.

    Args:
        df: DataFrame для проверки
        columns: Список требуемых колонок

    Returns:
        Кортеж (is_valid, список отсутствующих колонок)
    """
    missing = [col for col in columns if col not in df.columns]
    return len(missing) == 0, missing
