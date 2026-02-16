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


def find_hours_by_stats(
    df_aggregate_by_hour_and_day: pd.DataFrame,
    stats: Dict[str, float],
    tolerance: float = 1e-6
) -> Dict[str, Union[int, None]]:
    """
    Находит значения HOUR, соответствующие заданным stats['mean'] и stats['p90'],
    в колонках 'Ср.знач' и '90%' DataFrame df_aggregate_by_hour_and_day.

    Args:
        df_aggregate_by_hour_and_day: DataFrame с часами в индексе и колонками
                                      'Ср.знач', '90%' (как возвращает aggregate_by_hour_and_day).
        stats: Словарь с ключами 'mean' и 'p90', значениями которых нужно найти.
        tolerance: Допуск для сравнения float значений (по умолчанию 1e-6).

    Returns:
        Словарь с ключами 'mean_hour' и 'p90_hour', значениями - соответствующие часы (int)
        или None, если значение не найдено в пределах tolerance.

    Raises:
        ValueError: Если в DataFrame не найдены колонки 'Ср.знач' и/или '90%'.

    Example:
        >>> df_pivot = aggregate_by_hour_and_day(df)
        >>> daily_stats = calculate_daily_statistics(df_pivot)
        >>> stats = get_mean_and_p90(daily_stats)
        >>> hours = find_hours_by_stats(df_pivot, stats)
        >>> print(hours)
        {'mean_hour': 10, 'p90_hour': 11}
    """
    required_stat_columns = ['Ср.знач', '90%']
    missing_columns = [col for col in required_stat_columns if col not in df_aggregate_by_hour_and_day.columns]
    
    if missing_columns:
        raise ValueError(f"В DataFrame не найдены колонки: {missing_columns}")
    
    mean_target = stats.get('mean')
    p90_target = stats.get('p90')
    
    if mean_target is None or p90_target is None:
        raise ValueError("В словаре stats отсутствуют обязательные ключи 'mean' и/или 'p90'")
    
    mean_hour = None
    p90_hour = None
    
    # Поиск часа для среднего значения (Ср.знач)
    for hour, value in df_aggregate_by_hour_and_day['Ср.знач'].items():
        if abs(value - mean_target) <= tolerance:
            mean_hour = hour
            break
    
    # Поиск часа для 90-го перцентиля (90%)
    for hour, value in df_aggregate_by_hour_and_day['90%'].items():
        if abs(value - p90_target) <= tolerance:
            p90_hour = hour
            break
    
    return {'mean_hour': mean_hour, 'p90_hour': p90_hour}


def get_hourly_values_for_stats(
    df_aggregate_by_hour_and_day: pd.DataFrame,
    hours: Dict[str, int]
) -> Dict[str, Union[Dict[pd.Timestamp, float], None]]:
    """
    Находит значения за указанные часы (mean_hour и p90_hour) по каждому дню
    в DataFrame df_aggregate_by_hour_and_day.

    Args:
        df_aggregate_by_hour_and_day: DataFrame с часами в индексе и колонками
                                      с датами (Timestamp), 'Ср.знач', '90%'.
        hours: Словарь с ключами 'mean_hour' и 'p90_hour' - часы для поиска.

    Returns:
        Словарь с ключами 'mean_hour' и 'p90_hour'. Значения:
        - Если час найден в индексе: словарь {дата (Timestamp): значение (float)}
          только по колонкам-датам (исключая 'Ср.знач' и '90%').
        - Если час не найден или значение None: None.

    Raises:
        ValueError: Если в словаре hours отсутствуют обязательные ключи.

    Example:
        >>> df_pivot = aggregate_by_hour_and_day(df)
        >>> hours = {'mean_hour': 10, 'p90_hour': 11}
        >>> result = get_hourly_values_for_stats(df_pivot, hours)
        >>> print(result)
        {'mean_hour': {Timestamp('2023-06-19 00:00:00'): 101.0, ...}, 'p90_hour': {...}}
    """
    required_keys = ['mean_hour', 'p90_hour']
    missing_keys = [key for key in required_keys if key not in hours]
    
    if missing_keys:
        raise ValueError(f"В словаре hours отсутствуют обязательные ключи: {missing_keys}")
    
    result = {}
    
    # Находим колонки с датами (тип Timestamp)
    date_columns = [col for col in df_aggregate_by_hour_and_day.columns if isinstance(col, pd.Timestamp)]
    
    for hour_key in ['mean_hour', 'p90_hour']:
        hour_value = hours.get(hour_key)
        
        # Проверяем, что час не None и существует в индексе
        if hour_value is None or hour_value not in df_aggregate_by_hour_and_day.index:
            result[hour_key] = None
            continue
        
        # Получаем строку для данного часа
        row = df_aggregate_by_hour_and_day.loc[hour_value]
        
        # Извлекаем только значения по колонкам-датам
        day_values = {}
        for date_col in date_columns:
            day_values[date_col] = float(row[date_col])
        
        result[hour_key] = day_values
     
    return result


def aggregate_by_hour_and_operation(
    df: pd.DataFrame,
    hour_column: str = "HOUR",
    operation_column: str = "OPERATION_CODE",
    value_column: str = "OPERATION_COUNT",
    aggregation: str = "mean"
) -> pd.DataFrame:
    """
    Создает сводную таблицу по часам (HOUR) и кодам операций (OPERATION_CODE)
    с агрегированным значением OPERATION_COUNT по всем дням.

    Args:
        df: DataFrame с данными операций
        hour_column: Название колонки с часами (по умолчанию 'HOUR')
        operation_column: Название колонки с кодами операций (по умолчанию 'OPERATION_CODE')
        value_column: Название колонки для агрегирования (по умолчанию 'OPERATION_COUNT')
        aggregation: Метод агрегации. Допустимые значения:
                     - 'mean': среднее значение (по умолчанию)
                     - 'p90': 90-й перцентиль

    Returns:
        Pivot DataFrame где строки - часы (0-23), колонки - OPERATION_CODE,
        значения - агрегированное значение OPERATION_COUNT по всем дням.
        Отсутствующие комбинации заполнены нулями.

    Raises:
        KeyError: Если требуемые колонки не найдены в DataFrame
        ValueError: Если DataFrame пустой или передан неверный метод агрегации
        TypeError: Если колонка с часами или значениями не имеет числовой тип

    Example:
        >>> df = pd.DataFrame({
        ...     'OPERATION_COUNT': [1, 2, 3, 4],
        ...     'HOUR': [1, 1, 2, 2],
        ...     'OPERATION_CODE': ['A', 'B', 'A', 'B']
        ... })
        >>> result = aggregate_by_hour_and_operation(df)
        >>> print(result)
        OPERATION_CODE    A    B
        HOUR
        1                 1    2
        2                 3    4
    """
    # Валидация параметра aggregation
    valid_aggregations = ["mean", "p90"]
    if aggregation not in valid_aggregations:
        raise ValueError(f"Недопустимый метод агрегации: '{aggregation}'. "
                         f"Допустимые значения: {valid_aggregations}")
    # Проверка на пустой DataFrame
    if df.empty:
        raise ValueError("DataFrame пустой")

    # Проверка наличия необходимых колонок
    required_columns = [hour_column, operation_column, value_column]
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise KeyError(f"Колонки не найдены в DataFrame: {missing_columns}")

    # Проверка типа данных для колонки с часами
    if not pd.api.types.is_numeric_dtype(df[hour_column]):
        raise TypeError(f"Колонка '{hour_column}' должна иметь числовой тип")

    # Проверка типа данных для колонки со значениями
    if not pd.api.types.is_numeric_dtype(df[value_column]):
        raise TypeError(f"Колонка '{value_column}' должна иметь числовой тип")

    # Определяем функцию агрегации в зависимости от параметра aggregation
    if aggregation == "mean":
        agg_func = 'mean'
    elif aggregation == "p90":
        # Для 90-го перцентиля используем лямбда-функцию
        agg_func = lambda x: x.quantile(0.9)
    
    # Создаем pivot таблицу: строки - часы, колонки - коды операций
    pivot = pd.pivot_table(
        df,
        values=value_column,
        index=hour_column,
        columns=operation_column,
        aggfunc=agg_func,
        fill_value=0
    )

    # Убедимся, что все часы от 0 до 23 присутствуют в индексе
    all_hours = pd.Index(range(24), name=hour_column)
    pivot = pivot.reindex(all_hours, fill_value=0)

    # Сортируем колонки по алфавиту (коды операций)
    pivot = pivot.sort_index(axis=1)

    return pivot
