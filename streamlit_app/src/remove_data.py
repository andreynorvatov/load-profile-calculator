import pandas as pd
from typing import List, Union

def remove_weekends(df: pd.DataFrame, date_column: str = "DATE") -> pd.DataFrame:
    """
    Удаляет все выходные дни (субботу и воскресенье) из DataFrame.

    Args:
        df: DataFrame с данными
        date_column: Название колонки с датами (по умолчанию 'DATE')

    Returns:
        DataFrame без записей за выходные дни

    Raises:
        KeyError: Если колонка с датами не найдена
        TypeError: Если колонка с датами не имеет тип datetime
    """
    if date_column not in df.columns:
        raise KeyError(f"Колонка '{date_column}' не найдена в DataFrame")

    if not pd.api.types.is_datetime64_any_dtype(df[date_column]):
        raise TypeError(f"Колонка '{date_column}' должна иметь тип datetime")

    # В pandas: понедельник=0, воскресенье=6
    # Выходные: суббота (5) и воскресенье (6)
    mask = df[date_column].dt.weekday < 5  # только пн-пт (0-4)
    return df[mask].copy()


def remove_operation_codes(
    df: pd.DataFrame,
    operation_codes: List[Union[str, int]],
    code_column: str = "OPERATION_CODE"
) -> pd.DataFrame:
    """
    Удаляет строки из DataFrame, где OPERATION_CODE содержится в переданном списке.

    Args:
        df: DataFrame с данными
        operation_codes: Список кодов операций для удаления
        code_column: Название колонки с кодами операций (по умолчанию 'OPERATION_CODE')

    Returns:
        DataFrame без строк с указанными кодами операций

    Raises:
        KeyError: Если колонка с кодами операций не найдена
        ValueError: Если передан пустой список кодов

    Example:
        >>> df = pd.DataFrame({'OPERATION_CODE': [1, 2, 3], 'value': [10, 20, 30]})
        >>> result = remove_operation_codes(df, [2])
        >>> print(result)
           OPERATION_CODE  value
        0               1     10
        2               3     30
    """
    if code_column not in df.columns:
        raise KeyError(f"Колонка '{code_column}' не найдена в DataFrame")

    if not operation_codes:
        raise ValueError("Список кодов операций для удаления не может быть пустым")

    # Создаем маску для строк, которые НЕ содержат указанные коды
    # ~ инвертирует маску, чтобы оставить только строки с кодами, которых нет в списке
    mask = ~df[code_column].isin(operation_codes)

    return df[mask].copy()


def remove_days(
    df: pd.DataFrame,
    days_to_remove: List[Union[str, pd.Timestamp]],
    date_column: str = "DATE"
) -> pd.DataFrame:
    """
    Удаляет строки из DataFrame, где дата в указанной колонке содержится в переданном списке.

    Args:
        df: DataFrame с данными
        days_to_remove: Список дат (строки или Timestamp) для удаления
        date_column: Название колонки с датами (по умолчанию 'DATE')

    Returns:
        DataFrame без строк с указанными датами

    Raises:
        KeyError: Если колонка с датами не найдена
        ValueError: Если передан пустой список дат
        TypeError: Если колонка с датами не имеет тип datetime

    Example:
        >>> df = pd.DataFrame({'DATE': pd.date_range('2023-01-01', periods=3), 'value': [10, 20, 30]})
        >>> result = remove_days(df, ['2023-01-02'])
        >>> print(result)
                DATE  value
        0 2023-01-01     10
        2 2023-01-03     30
    """
    if date_column not in df.columns:
        raise KeyError(f"Колонка '{date_column}' не найдена в DataFrame")

    if not days_to_remove:
        raise ValueError("Список дат для удаления не может быть пустым")

    if not pd.api.types.is_datetime64_any_dtype(df[date_column]):
        raise TypeError(f"Колонка '{date_column}' должна иметь тип datetime")

    # Преобразуем строки в Timestamp если необходимо
    dates_to_remove = []
    for day in days_to_remove:
        if isinstance(day, str):
            dates_to_remove.append(pd.to_datetime(day))
        else:
            dates_to_remove.append(day)

    # Создаем маску для строк, которые НЕ содержат указанные даты
    mask = ~df[date_column].isin(dates_to_remove)

    return df[mask].copy()