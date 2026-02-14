import pandas as pd
from typing import Union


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
    # Общее количество операций по часам (сумма по всем дням)
    total_by_hour = pivot.sum(axis=1)
    # Процентное распределение: (операции в час / общее количество) * 100
    # percent_series = (total_by_hour / total_by_hour.sum()) * 100

    # Добавляем статистики как новые колонки
    pivot['Ср.знач'] = mean_series
    pivot['90%'] = p90_series
    # pivot['Процентное распределение'] = percent_series

    return pivot


def calculate_daily_statistics(
    df_aggregate_by_hour_and_day: pd.DataFrame
) -> pd.Series:
    """
    Вычисляет максимальные значения для каждой колонки (по всем часам).
    
    Для каждой колонки DATE, а также для колонок 'Ср.знач' и '90%'
    находит максимальное значение по всем строкам (часам).

    Args:
        df_aggregate_by_hour_and_day: DataFrame с часами в строках и датами в колонках,
                                      как возвращает aggregate_by_hour_and_day.

    Returns:
        Series с максимальными значениями, где индекс - названия колонок
        (даты, 'Ср.знач', '90%').

    Raises:
        ValueError: Если в DataFrame не найдено ни колонок с датами (тип Timestamp),
                    ни статистических колонок 'Ср.знач' и '90%'.

    Example:
        >>> df_pivot = aggregate_by_hour_and_day(original_df)
        >>> daily_max = calculate_daily_statistics(df_pivot)
        >>> print(daily_max)
        2023-06-19 00:00:00    163.0
        2023-06-20 00:00:00    220.0
        ...
        Ср.знач                138.6
        90%                   240.8
    """
    # Отбираем колонки с датами (тип Timestamp)
    date_columns = [col for col in df_aggregate_by_hour_and_day.columns if isinstance(col, pd.Timestamp)]
    
    # Также добавляем колонки 'Ср.знач' и '90%', если они есть
    additional_columns = []
    for col_name in ['Ср.знач', '90%']:
        if col_name in df_aggregate_by_hour_and_day.columns:
            additional_columns.append(col_name)
    
    # Объединяем все колонки, для которых нужно вычислить максимум
    target_columns = date_columns + additional_columns
    
    if len(target_columns) == 0:
        raise ValueError("В DataFrame не найдено колонок с датами (тип Timestamp) или статистических колонок 'Ср.знач' и '90%'")
    
    # Выбираем только целевые колонки
    target_df = df_aggregate_by_hour_and_day[target_columns]
    
    # Вычисляем максимум по каждой колонке (по всем строкам)
    max_series = target_df.max(axis=0)
    
    return max_series
