"""
Агрегация данных для расчёта профиля нагрузочного тестирования.
"""


import pandas as pd

from src.config import METRIC_DEVIATION_MEAN
from src.config import METRIC_DEVIATION_P90
from src.config import METRIC_MEAN_HOUR
from src.config import METRIC_P90_HOUR
from src.config import METRIC_PEAK_HOUR
from src.types import PeakHourData


def aggregate_by_hour_and_day(
    df: pd.DataFrame,
    date_column: str = "DATE",
    hour_column: str = "HOUR",
    value_column: str = "OPERATION_COUNT",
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
        aggfunc="sum",
        fill_value=0,
    )

    # Убедимся, что все часы от 0 до 23 присутствуют в индексе
    all_hours = pd.Index(range(24), name=hour_column)
    pivot = pivot.reindex(all_hours, fill_value=0)

    # Сортируем колонки с датами по возрастанию
    pivot = pivot.sort_index(axis=1)

    # Преобразуем колонки с датами (Timestamp) в строки для единообразия типов
    pivot.columns = [
        col.strftime("%Y-%m-%d") if isinstance(col, pd.Timestamp) else col
        for col in pivot.columns
    ]

    # Вычисляем статистики по всем дням для каждого часа
    mean_series = pivot.mean(axis=1)
    p90_series = pivot.quantile(0.9, axis=1)

    # Добавляем статистики как новые колонки
    pivot["Ср.знач"] = mean_series
    pivot["90%"] = p90_series

    return pivot


def get_peak_hour(df: pd.DataFrame) -> PeakHourData:
    """
    Функция для получения максимальных значений и их индексов из DataFrame.

    Args:
        df: DataFrame с колонками 'Ср.знач' и '90%'

    Returns:
        Словарь с максимальными значениями и их индексами:
        {
            "mean": {"value": ..., "hour": ...},
            "90_pct": {"value": ..., "hour": ...}
        }
    """
    return {
        "mean": {
            "value": df["Ср.знач"].max(),
            "hour": df["Ср.знач"].idxmax(),
        },
        "90_pct": {
            "value": df["90%"].max(),
            "hour": df["90%"].idxmax(),
        },
    }


def get_aggregated_stats_from_pivot(
    pivot_df: pd.DataFrame,
    peak_hour_data: PeakHourData,
) -> pd.DataFrame:
    """
    Извлекает агрегированную статистику из pivot-таблицы и возвращает DataFrame.

    Статистика включает:
    1. Максимальные значения каждой из колонок
    2. Значения для mean hour каждой из колонок
    3. Значения для 90_pct hour каждой из колонок
    4. Отклонение в процентах между п.1 и п.2
    5. Отклонение в процентах между п.1 и п.3

    Args:
        pivot_df: DataFrame с часами в строках, датами и статистиками в колонках.
                  Ожидаемые колонки: даты, 'Ср.знач', '90%'.
        peak_hour_data: Результат вызова get_peak_hour(pivot_df), содержащий:
                        - 'mean': {'value': ..., 'hour': ...}
                        - '90_pct': {'value': ..., 'hour': ...}

    Returns:
        DataFrame с метриками в строках и колонками из исходного pivot_df.
        Индексы строк: 'Пик-час дня', 'mean_hour', 'p90_hour', 'deviation_mean_%', 'deviation_p90_%'
        Информация о пиковых часах добавляется в атрибуты:
        - attrs['mean_hour_info'] = {'value': ..., 'hour': ...}
        - attrs['p90_hour_info'] = {'value': ..., 'hour': ...}

    Raises:
        ValueError: Если DataFrame пустой или не содержит необходимых колонок.
        KeyError: Если в peak_hour_data отсутствуют ожидаемые ключи.
    """
    if pivot_df.empty:
        raise ValueError("Pivot DataFrame пустой")

    # Проверяем наличие колонок 'Ср.знач' и '90%'
    required_stat_cols = ["Ср.знач", "90%"]
    missing_cols = [col for col in required_stat_cols if col not in pivot_df.columns]
    if missing_cols:
        raise ValueError(f"В pivot DataFrame не найдены колонки: {missing_cols}")

    # Проверяем структуру peak_hour_data
    if "mean" not in peak_hour_data or "90_pct" not in peak_hour_data:
        raise KeyError(
            "peak_hour_data должен содержать ключи 'mean' и '90_pct'"
        )
    if "hour" not in peak_hour_data["mean"] or "hour" not in peak_hour_data["90_pct"]:
        raise KeyError(
            "peak_hour_data['mean'] должен иметь ключ 'hour', а ['90_pct'] - 'hour'"
        )

    mean_peak_hour = peak_hour_data["mean"]["hour"]
    p90_peak_hour = peak_hour_data["90_pct"]["hour"]

    # Получаем все колонки (даты + статистики)
    all_columns = pivot_df.columns.tolist()

    # Собираем данные для каждого ряда
    data = {}

    # 1. Максимальные значения каждой колонки
    max_vals = []
    for col in all_columns:
        max_vals.append(float(pivot_df[col].max()))
    data[METRIC_PEAK_HOUR] = max_vals

    # 2. Значения для mean hour каждой колонки
    mean_hour_vals = []
    for col in all_columns:
        mean_hour_vals.append(float(pivot_df.loc[mean_peak_hour, col]))
    data[METRIC_MEAN_HOUR] = mean_hour_vals

    # 3. Значения для 90_pct hour каждой колонки
    p90_hour_vals = []
    for col in all_columns:
        p90_hour_vals.append(float(pivot_df.loc[p90_peak_hour, col]))
    data[METRIC_P90_HOUR] = p90_hour_vals

    # 4. Отклонение в процентах между максимумом и mean hour
    deviation_mean_vals = []
    for i, _col in enumerate(all_columns):
        max_val = max_vals[i]
        mean_hour_val = mean_hour_vals[i]
        if max_val == 0:
            deviation_mean_vals.append(0.0)
        else:
            deviation = ((max_val - mean_hour_val) / max_val) * 100
            deviation_mean_vals.append(round(float(deviation), 2))
    data[METRIC_DEVIATION_MEAN] = deviation_mean_vals

    # 5. Отклонение в процентах между максимумом и 90_pct hour
    deviation_p90_vals = []
    for i, _col in enumerate(all_columns):
        max_val = max_vals[i]
        p90_hour_val = p90_hour_vals[i]
        if max_val == 0:
            deviation_p90_vals.append(0.0)
        else:
            deviation = ((max_val - p90_hour_val) / max_val) * 100
            deviation_p90_vals.append(round(float(deviation), 2))
    data[METRIC_DEVIATION_P90] = deviation_p90_vals

    # Создаем DataFrame
    result_df = pd.DataFrame(data, index=all_columns).T
    result_df.index.name = "Метрика"

    # Добавляем информацию о пиковых часах как атрибуты
    result_df.attrs["mean_hour_info"] = {
        "value": float(peak_hour_data["mean"]["value"]),
        "hour": int(peak_hour_data["mean"]["hour"]),
    }
    result_df.attrs["p90_hour_info"] = {
        "value": float(peak_hour_data["90_pct"]["value"]),
        "hour": int(peak_hour_data["90_pct"]["hour"]),
    }

    return result_df


def get_min_max_from_aggregated_stats(
    aggregated_stats_df: pd.DataFrame,
) -> dict[str, dict[str, float]]:
    """
    Вычисляет минимумы и максимумы для строк:
    'Интенсивность в итоговый пик-час (ср.знач.)' и
    'Интенсивность в итоговый пик-час (90 персентиль)'
    по всем колонкам входного DataFrame.

    Args:
        aggregated_stats_df: DataFrame с метриками в строках (результат get_aggregated_stats_from_pivot).
                           Ожидаемые строки: 'Интенсивность в итоговый пик-час (ср.знач.)',
                           'Интенсивность в итоговый пик-час (90 персентиль)'.

    Returns:
        Словарь с структурой:
        {
            'Интенсивность в итоговый пик-час (ср.знач.)': {
                'min': float,
                'max': float
            },
            'Интенсивность в итоговый пик-час (90 персентиль)': {
                'min': float,
                'max': float
            }
        }

    Raises:
        ValueError: Если DataFrame пустой или не содержит необходимых строк.
    """
    if aggregated_stats_df.empty:
        raise ValueError("aggregated_stats_df пустой")

    required_rows = [METRIC_MEAN_HOUR, METRIC_P90_HOUR]
    missing_rows = [row for row in required_rows if row not in aggregated_stats_df.index]
    if missing_rows:
        raise ValueError(f"В aggregated_stats_df не найдены строки: {missing_rows}")

    result = {}

    for row in required_rows:
        row_data = aggregated_stats_df.loc[row].astype(float)
        # Исключаем нули из расчета минимума и максимума
        non_zero_data = row_data[row_data != 0]
        if non_zero_data.empty:
            # Если все значения равны нулю, возвращаем 0 для min и max
            result[row] = {"min": 0.0, "max": 0.0}
        else:
            result[row] = {
                "min": float(non_zero_data.min()),
                "max": float(non_zero_data.max()),
            }

    return result


def get_days_with_peak_hour_outside_range(
    aggregated_stats_df: pd.DataFrame,
    min_value: float,
    max_value: float,
    metric_name: str = METRIC_MEAN_HOUR,
) -> list[str]:
    """
    Возвращает список дней (колонок с датами), значение указанной метрики которых
    не попадает в указанный диапазон. Границы диапазона не входят в допустимые значения,
    т.е. день считается вне диапазона, если значение <= min_value или >= max_value.

    Args:
        aggregated_stats_df: DataFrame с метриками в строках (результат get_aggregated_stats_from_pivot).
        min_value: Нижняя граница диапазона.
        max_value: Верхняя граница диапазона.
        metric_name: Название строки (метрики) для проверки. По умолчанию 'Пик-час дня'.
                     Примеры: 'Интенсивность в итоговый пик-час (ср.знач.)',
                     'Интенсивность в итоговый пик-час (90 персентиль)'.

    Returns:
        Список имен колонок-дат, где значение в указанной метрике <= min_value или >= max_value.
        Возвращает пустой список, если все значения строго между min_value и max_value.

    Raises:
        ValueError: Если DataFrame пустой, min_value > max_value, или отсутствует строка 'Пик-час дня'.
        TypeError: Если значения в строке 'Пик-час дня' не могут быть преобразованы в float.

    Example:
        >>> df = pd.DataFrame({
        ...     '2023-06-19': [163],
        ...     '2023-06-20': [220],
        ...     'Ср.знач': [127.33],
        ...     '90%': [239]
        ... }, index=['Пик-час дня'])
        >>> get_days_with_peak_hour_outside_range(df, 200, 250)
        ['2023-06-19']
    """
    # Валидация
    if aggregated_stats_df.empty:
        raise ValueError("aggregated_stats_df пустой")

    if min_value > max_value:
        raise ValueError(
            f"min_value ({min_value}) не может быть больше max_value ({max_value})"
        )

    if metric_name not in aggregated_stats_df.index:
        raise ValueError(f"В aggregated_stats_df отсутствует строка '{metric_name}'")

    # Определяем колонки с датами (исключаем статистические колонки)
    stat_cols = ["Ср.знач", "90%"]
    date_columns = [
        col for col in aggregated_stats_df.columns if col not in stat_cols
    ]

    # Получаем значения для указанной метрики только для колонок с датами
    peak_hour_series = aggregated_stats_df.loc[metric_name, date_columns]

    # Преобразуем в float (на случай, если тип другой)
    peak_hour_series = peak_hour_series.astype(float)

    # Находим колонки, где значение вне диапазона (включая границы)
    outside_range = peak_hour_series[
        (peak_hour_series <= min_value) | (peak_hour_series >= max_value)
    ]

    return outside_range.index.tolist()


def aggregate_by_hour_and_operation(
    df: pd.DataFrame,
    hour_column: str = "HOUR",
    operation_column: str = "OPERATION_CODE",
    value_column: str = "OPERATION_COUNT",
    aggregation: str = "mean",
    exclude_dates: list[pd.Timestamp | str] | None = None,
    date_column: str = "DATE",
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
        exclude_dates: Список дат для исключения из агрегации (по умолчанию None).
                       Даты могут быть в формате pd.Timestamp или строки 'YYYY-MM-DD'.
        date_column: Название колонки с датами (по умолчанию 'DATE').
                     Используется только если указан exclude_dates.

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
        raise ValueError(
            f"Недопустимый метод агрегации: '{aggregation}'. "
            f"Допустимые значения: {valid_aggregations}"
        )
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

    # Фильтрация дат, если указан exclude_dates
    if exclude_dates:
        df = df.copy()
        # Преобразуем даты к строковому формату для сравнения
        exclude_dates_str = [
            pd.Timestamp(d).strftime("%Y-%m-%d") if not isinstance(d, str) else d
            for d in exclude_dates
        ]
        # Преобразуем колонку с датами в строки для фильтрации
        df["_date_str"] = df[date_column].apply(
            lambda x: pd.Timestamp(x).strftime("%Y-%m-%d")
        )
        df = df[~df["_date_str"].isin(exclude_dates_str)]
        df = df.drop(columns=["_date_str"])

    # Определяем функцию агрегации в зависимости от параметра aggregation
    if aggregation == "mean":
        agg_func = "mean"
    elif aggregation == "p90":

        def _p90_agg(x):
            """Агрегация по 90-му перцентилю."""
            return x.quantile(0.9)

        agg_func = _p90_agg

    # Создаем pivot таблицу: строки - часы, колонки - коды операций
    pivot = pd.pivot_table(
        df,
        values=value_column,
        index=hour_column,
        columns=operation_column,
        aggfunc=agg_func,
        fill_value=0,
    )

    # Убедимся, что все часы от 0 до 23 присутствуют в индексе
    all_hours = pd.Index(range(24), name=hour_column)
    pivot = pivot.reindex(all_hours, fill_value=0)

    # Сортируем колонки по алфавиту (коды операций)
    pivot = pivot.sort_index(axis=1)

    return pivot
