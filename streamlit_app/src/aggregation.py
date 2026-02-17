import pandas as pd
from typing import Union, Dict


def aggregate_by_hour_and_day(
    df: pd.DataFrame,
    date_column: str = "DATE",
    hour_column: str = "HOUR",
    value_column: str = "OPERATION_COUNT"
) -> pd.DataFrame:
    """
    Агрегирует данные по дням (DATE) и часам (HOUR) с суммированием OPERATION_COUNT.
    Возвращает pivot-таблицу где строки - часы (0-23), колонки - даты, а также
    дополнительные колонки со статистиками: среднее, 90-й перцентиль и процентное распределение.

    Args:
        df: DataFrame с данными операций
        date_column: Название колонки с датами (по умолчанию 'DATE')
        hour_column: Название колонки с часами (по умолчанию 'HOUR')
        value_column: Название колонки для суммирования (по умолчанию 'OPERATION_COUNT')

    Returns:
        Pivot DataFrame с часами в строках, датами и статистиками в колонках.
        Статистики: 'Ср.знач' (среднее по всем дням), '90%' (90-й перцентиль),
        'Процентное распределение' (процент от общего количества операций).
        Отсутствующие комбинации заполнены нулями.

    Raises:
        KeyError: Если требуемые колонки не найдены в DataFrame
        ValueError: Если DataFrame пустой
        TypeError: Если колонка с датами не имеет тип datetime

    Example:
        >>> df = pd.DataFrame({
        ...     'OPERATION_COUNT': [1, 2, 3],
        ...     'DATE': pd.to_datetime(['2026-02-11', '2026-02-11', '2026-02-12']),
        ...     'HOUR': [1, 1, 2]
        ... })
        >>> result = aggregate_by_hour_and_day(df)
        >>> print(result)
        DATE  2026-02-11  2026-02-12  Ср.знач   90%  Процентное распределение
        HOUR                                                             
        1              3          0       1.5    2.0                     50.0
        2              0          3       3.0    3.0                     50.0
    """
    # Проверка на пустой DataFrame
    if df.empty:
        raise ValueError("DataFrame пустой")

    # Проверка наличия необходимых колонок
    required_columns = [date_column, hour_column, value_column]
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise KeyError(f"Колонки не найдены в DataFrame: {missing_columns}")

    # Проверка типа данных для колонки с датами
    if not pd.api.types.is_datetime64_any_dtype(df[date_column]):
        raise TypeError(f"Колонка '{date_column}' должна иметь тип datetime")

    # Проверка типа данных для колонки с часами
    if not pd.api.types.is_numeric_dtype(df[hour_column]):
        raise TypeError(f"Колонка '{hour_column}' должна иметь числовой тип")

    # Проверка типа данных для колонки со значениями
    if not pd.api.types.is_numeric_dtype(df[value_column]):
        raise TypeError(f"Колонка '{value_column}' должна иметь числовой тип")

    # Создаем pivot таблицу: строки - часы, колонки - даты, значения - сумма
    pivot = pd.pivot_table(
        df,
        values=value_column,
        index=hour_column,
        columns=date_column,
        aggfunc='sum',
        fill_value=0
    )

    # Убедимся, что все часы от 0 до 23 присутствуют в индексе
    all_hours = pd.Index(range(24), name=hour_column)
    pivot = pivot.reindex(all_hours, fill_value=0)

    # Сортируем колонки с датами по возрастанию
    pivot = pivot.sort_index(axis=1)

    # Вычисляем статистики по всем дням для каждого часа
    # Среднее значение по всем дням для каждого часа
    mean_series = pivot.mean(axis=1)
    # 90-й перцентиль по всем дням для каждого часа
    p90_series = pivot.quantile(0.9, axis=1)

    # Добавляем статистики как новые колонки
    pivot['Ср.знач'] = mean_series
    pivot['90%'] = p90_series


    return pivot

def get_mean_and_p90(daily_stats: pd.Series) -> Dict[str, float]:
    """
    Извлекает среднее значение (Ср.знач) и 90-й перцентиль (90%) из Series,
    возвращаемой calculate_daily_statistics.

    Args:
        daily_stats: Series с результатами calculate_daily_statistics, где индекс
                     содержит даты и статистические колонки 'Ср.знач' и '90%'.

    Returns:
        Словарь с ключами 'mean' (среднее значение) и 'p90' (90-й перцентиль).

    Raises:
        ValueError: Если в Series не найдены обязательные колонки 'Ср.знач' и/или '90%'.
    """
    mean_value = daily_stats.get('Ср.знач')
    p90_value = daily_stats.get('90%')
    
    if mean_value is None or p90_value is None:
        raise ValueError("В Series не найдены обязательные колонки 'Ср.знач' и/или '90%'")
    
    return {'mean': mean_value, 'p90': p90_value}

def get_peak_hour(df):
    """
    Функция для получения максимальных значений и их индексов из DataFrame
    
    Параметры:
    df - входной DataFrame с колонками 'Ср.знач' и '90%'
    
    Возвращает:
    Словарь с максимальными значениями и их индексами
    """
    
    return {
        "mean": {
            "value": df['Ср.знач'].max(),
            "hour": df['Ср.знач'].idxmax()
        },
        "90_pct": {
            "value": df['90%'].max(),
            "ohouru": df['90%'].idxmax(),
        }
    }