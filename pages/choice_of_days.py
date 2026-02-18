"""
Страница выбора дней и агрегации данных.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import METRIC_MEAN_HOUR
from src.core.aggregation import aggregate_by_hour_and_day
from src.core.aggregation import get_aggregated_stats_from_pivot
from src.core.aggregation import get_days_with_peak_hour_outside_range
from src.core.aggregation import get_min_max_from_aggregated_stats
from src.core.aggregation import get_peak_hour


def _init_session_state() -> None:
    """Инициализация session state значениями по умолчанию."""
    defaults = {
        "AGGREGATED_DATAFRAME": None,
        "NOT_SUITABLE_DAYS": [],
        "EXCLUDE_ALL_ENABLED": False,
        "PREV_EXCLUDE_ALL_ENABLED": False,
        "INTENSITY_MIN_RANGE": None,
        "INTENSITY_MAX_RANGE": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _get_available_dates(aggregated_df: pd.DataFrame) -> list[str]:
    """
    Получение отсортированного списка доступных дат из агрегированного DataFrame.

    Args:
        aggregated_df: Агрегированный DataFrame

    Returns:
        Отсортированный список дат в формате YYYY-MM-DD
    """
    date_columns = [
        col
        for col in aggregated_df.columns
        if col not in ["Ср.знач", "90%"]
    ]

    available_dates = []
    for col in date_columns:
        if isinstance(col, pd.Timestamp):
            available_dates.append(col.strftime("%Y-%m-%d"))
        else:
            available_dates.append(str(col))

    return sorted(available_dates)


def _validate_excluded_days(valid_dates: list[str]) -> None:
    """
    Очистка списка исключенных дней от невалидных значений.

    Args:
        valid_dates: Список валильных дат
    """
    key = "NOT_SUITABLE_DAYS"
    if key not in st.session_state:
        return

    current_val = st.session_state[key]
    if isinstance(current_val, list):
        valid_val = [d for d in current_val if d in valid_dates]
        if valid_val != current_val:
            st.session_state[key] = valid_val


def _convert_days_to_strings(days: list) -> list[str]:
    """
    Преобразование списка дат в строки формата YYYY-MM-DD.

    Args:
        days: Список дат (Timestamp или строки)

    Returns:
        Список строк в формате YYYY-MM-DD
    """
    result = []
    for day in days:
        if isinstance(day, pd.Timestamp):
            result.append(day.strftime("%Y-%m-%d"))
        else:
            result.append(str(day))
    return result


def _handle_exclude_all(
    days_with_peak_hour_outside_range: list,
) -> None:
    """
    Обработка активации чекбокса исключения всех неподходящих дней.

    Args:
        days_with_peak_hour_outside_range: Список неподходящих дней
    """
    outside_days_as_strings = _convert_days_to_strings(
        days_with_peak_hour_outside_range
    )

    new_excluded = sorted(
        set(st.session_state.NOT_SUITABLE_DAYS + outside_days_as_strings)
    )

    if new_excluded != st.session_state.NOT_SUITABLE_DAYS:
        st.session_state.NOT_SUITABLE_DAYS = new_excluded
        st.session_state.exclude_days_multiselect = new_excluded
        st.session_state.PREV_EXCLUDE_ALL_ENABLED = (
            st.session_state.EXCLUDE_ALL_ENABLED
        )
        st.rerun()


def _render_filters(
    available_dates: list[str],
    days_with_peak_hour_outside_range: list,
    min_max_from_aggregated_stats: dict,
) -> None:
    """
    Отображение панели фильтров в sidebar.

    Args:
        available_dates: Список доступных дат
        days_with_peak_hour_outside_range: Список неподходящих дней
        min_max_from_aggregated_stats: Мин/макс значения интенсивности
    """
    st.sidebar.subheader(":material/instant_mix: Фильтрация данных")

    # Чекбокс для автоматического исключения всех неподходящих дней
    exclude_all = st.sidebar.checkbox(
        "Исключить неподходящие дни",
        value=st.session_state.EXCLUDE_ALL_ENABLED,
        key="exclude_all_outside_range_cb",
    )

    # Синхронизируем состояние
    if exclude_all != st.session_state.EXCLUDE_ALL_ENABLED:
        st.session_state.EXCLUDE_ALL_ENABLED = exclude_all

    # Если чекбокс был активирован (изменился с False на True)
    if (
        st.session_state.EXCLUDE_ALL_ENABLED
        and not st.session_state.PREV_EXCLUDE_ALL_ENABLED
    ):
        _handle_exclude_all(days_with_peak_hour_outside_range)
    else:
        st.session_state.PREV_EXCLUDE_ALL_ENABLED = (
            st.session_state.EXCLUDE_ALL_ENABLED
        )

    # Поля для ручного ввода диапазона интенсивностей
    default_min = min_max_from_aggregated_stats.get(METRIC_MEAN_HOUR, {}).get(
        "min", 0
    )
    default_max = min_max_from_aggregated_stats.get(METRIC_MEAN_HOUR, {}).get(
        "max", 0
    )

    # Инициализация значений по умолчанию при первом запуске
    if st.session_state.INTENSITY_MIN_RANGE is None:
        st.session_state.INTENSITY_MIN_RANGE = default_min
    if st.session_state.INTENSITY_MAX_RANGE is None:
        st.session_state.INTENSITY_MAX_RANGE = default_max

    col_min, col_max = st.sidebar.columns(2)
    with col_min:
        intensity_min = st.number_input(
            "Мин. интенсивность",
            value=float(st.session_state.INTENSITY_MIN_RANGE),
            key="intensity_min_input",
            min_value=0.0,
        )
    with col_max:
        intensity_max = st.number_input(
            "Макс. интенсивность",
            value=float(st.session_state.INTENSITY_MAX_RANGE),
            key="intensity_max_input",
            min_value=0.0,
        )

    # Обновляем session_state при изменении значений
    if intensity_min != st.session_state.INTENSITY_MIN_RANGE:
        st.session_state.INTENSITY_MIN_RANGE = intensity_min
        st.rerun()
    if intensity_max != st.session_state.INTENSITY_MAX_RANGE:
        st.session_state.INTENSITY_MAX_RANGE = intensity_max
        st.rerun()

    # Мультиселект для выбора дат, которые нужно исключить из графика
    selected_dates = st.sidebar.multiselect(
        "Исключить дни из графика",
        options=available_dates,
        default=st.session_state.NOT_SUITABLE_DAYS,
        key="exclude_days_multiselect",
        help="Исключенные дни будут удалены с графика и из дальнейшего расчета",
    )

    # Если выбор изменился, обновляем session_state и перерисовываем
    if selected_dates != st.session_state.NOT_SUITABLE_DAYS:
        st.session_state.NOT_SUITABLE_DAYS = selected_dates
        st.rerun()


def _get_all_date_columns(aggregated_df: pd.DataFrame) -> list:
    """
    Получение списка всех колонок с датами.

    Args:
        aggregated_df: Агрегированный DataFrame

    Returns:
        Список колонок с датами
    """
    return [
        col
        for col in aggregated_df.columns
        if col not in ["Ср.знач", "90%"]
    ]


def _get_filtered_date_columns(
    aggregated_df: pd.DataFrame,
    excluded_days: list[str],
) -> list:
    """
    Получение списка колонок с датами, исключая указанные дни.

    Args:
        aggregated_df: Агрегированный DataFrame
        excluded_days: Список дат для исключения

    Returns:
        Список колонок с датами
    """
    all_date_columns = [
        col
        for col in aggregated_df.columns
        if col not in ["Ср.знач", "90%"]
    ]

    date_columns = []
    for col in all_date_columns:
        if isinstance(col, pd.Timestamp):
            col_str = col.strftime("%Y-%m-%d")
        else:
            col_str = str(col)
        if col_str not in excluded_days:
            date_columns.append(col)

    return date_columns


def _render_aggregated_data(aggregated_df: pd.DataFrame) -> None:
    """
    Отображение агрегированных данных.

    Args:
        aggregated_df: Агрегированный DataFrame
    """
    st.markdown("##### Агрегированные данные (по часам и дням)")
    st.dataframe(aggregated_df, width="stretch")


def _render_stats_table(
    aggregated_stats_from_pivot: pd.DataFrame,
    min_max_from_aggregated_stats: dict,
    days_with_peak_hour_outside_range: list,
    excluded_days: list[str],
) -> None:
    """
    Отображение таблицы статистики.

    Args:
        aggregated_stats_from_pivot: Pivot таблица статистики
        min_max_from_aggregated_stats: Мин/макс значения
        days_with_peak_hour_outside_range: Список неподходящих дней
        excluded_days: Список дней, исключенных пользователем вручную
    """
    st.markdown("---")
    st.markdown("##### Распределение операций по часам (все дни)")
    st.dataframe(aggregated_stats_from_pivot, width="stretch")

    st.markdown("##### Диапазон интенсивности")
    if min_max_from_aggregated_stats:
        intensity_df = pd.DataFrame(
            [
                {
                    "Метрика": metric,
                    "Min": f"{stats['min']:.1f}",
                    "Max": f"{stats['max']:.1f}",
                }
                for metric, stats in min_max_from_aggregated_stats.items()
            ]
        )
        st.dataframe(intensity_df, hide_index=True, use_container_width=True)
    else:
        st.info("Нет данных о диапазоне интенсивности")

    # Исключаем дни, которые пользователь добавил вручную
    days_with_peak_hour_outside_range_filtered = [
        day
        for day in days_with_peak_hour_outside_range
        if day not in excluded_days
    ]

    st.markdown("##### Неподходящие дни")
    if days_with_peak_hour_outside_range_filtered:
        st.warning(
            ", ".join(str(day) for day in sorted(days_with_peak_hour_outside_range_filtered))
        )
    else:
        st.success("Все дни подходят")


def _render_chart(
    aggregated_df: pd.DataFrame,
    date_columns: list,
    key: str = "hourly_chart",
    title: str = "Операции по часам для каждого дня",
) -> None:
    """
    Отрисовка графика операций по часам.

    Args:
        aggregated_df: Агрегированный DataFrame
        date_columns: Список колонок с датами для отображения
        key: Уникальный ключ для виджета plotly_chart
        title: Заголовок графика
    """
    if len(date_columns) == 0:
        st.info("Нет данных для построения графика")
        return

    # Подготавливаем данные для графика: преобразуем из wide в long format
    chart_data = aggregated_df[date_columns].reset_index()
    chart_data_melted = pd.melt(
        chart_data,
        id_vars=["HOUR"],
        value_vars=date_columns,
        var_name="Дата",
        value_name="Количество операций",
    )

    # Преобразуем HOUR в целые числа для корректного отображения
    chart_data_melted["HOUR"] = chart_data_melted["HOUR"].astype(int)

    # Создаем линейный график для всех дней
    fig = px.line(
        chart_data_melted,
        x="HOUR",
        y="Количество операций",
        color="Дата",
        title=title,
        labels={
            "HOUR": "Час",
            "Количество операций": "Количество операций",
        },
        height=600,
        markers=True,
    )

    # Настраиваем отображение
    fig.update_layout(
        xaxis={
            "tickmode": "linear",
            "tick0": 0,
            "dtick": 1,
            "title": "Час",
            "range": [-0.5, 23.5],
        },
        yaxis_title="Количество операций",
        legend_title="Дата",
        hovermode="x unified",
    )

    # Отображаем график
    st.plotly_chart(fig, width="stretch", key=key)


def _perform_aggregation(df: pd.DataFrame) -> tuple:
    """
    Выполнение агрегации данных и вычисление статистики.

    Args:
        df: Исходный DataFrame

    Returns:
        Кортеж с агрегированными данными и статистикой
    """
    aggregated_df = aggregate_by_hour_and_day(df)
    st.session_state.AGGREGATED_DATAFRAME = aggregated_df

    peak_hour_data = get_peak_hour(aggregated_df)
    aggregated_stats_from_pivot = get_aggregated_stats_from_pivot(
        aggregated_df, peak_hour_data
    )
    min_max_from_aggregated_stats = get_min_max_from_aggregated_stats(
        aggregated_stats_from_pivot
    )

    # Используем пользовательские значения или значения по умолчанию
    if st.session_state.INTENSITY_MIN_RANGE is not None:
        mi = st.session_state.INTENSITY_MIN_RANGE
    else:
        mi = min_max_from_aggregated_stats.get(METRIC_MEAN_HOUR).get("min")

    if st.session_state.INTENSITY_MAX_RANGE is not None:
        mx = st.session_state.INTENSITY_MAX_RANGE
    else:
        mx = min_max_from_aggregated_stats.get(METRIC_MEAN_HOUR).get("max")

    days_with_peak_hour_outside_range = get_days_with_peak_hour_outside_range(
        aggregated_stats_from_pivot, mi, mx
    )

    return (
        aggregated_df,
        aggregated_stats_from_pivot,
        min_max_from_aggregated_stats,
        days_with_peak_hour_outside_range,
    )


def main():
    _init_session_state()

    # Проверяем наличие отфильтрованных данных
    if st.session_state.FILTERED_DATAFRAME is None:
        st.warning(
            "Загрузите данные на странице 'Загрузка данных'",
            icon=":material/brightness_alert:",
        )
        return

    df = st.session_state.FILTERED_DATAFRAME

    try:
        with st.spinner("Выполняется агрегация данных..."):
            (
                aggregated_df,
                aggregated_stats_from_pivot,
                min_max_from_aggregated_stats,
                days_with_peak_hour_outside_range,
            ) = _perform_aggregation(df)

        # Получаем список доступных дат
        available_dates = _get_available_dates(aggregated_df)

        # Очищаем NOT_SUITABLE_DAYS от невалидных значений
        _validate_excluded_days(available_dates)

        # Отображаем фильтры
        _render_filters(
            available_dates, days_with_peak_hour_outside_range, min_max_from_aggregated_stats
        )

        # Отображаем агрегированные данные
        _render_aggregated_data(aggregated_df)

        # Отображаем таблицу статистики
        _render_stats_table(
            aggregated_stats_from_pivot,
            min_max_from_aggregated_stats,
            days_with_peak_hour_outside_range,
            st.session_state.NOT_SUITABLE_DAYS,
        )

        # Получаем все колонки с датами (без фильтрации)
        all_date_columns = _get_all_date_columns(aggregated_df)

        # Получаем отфильтрованные колонки с датами
        date_columns = _get_filtered_date_columns(
            aggregated_df, st.session_state.NOT_SUITABLE_DAYS
        )

        # Отображаем график с фильтрацией
        st.markdown("---")
        _render_chart(
            aggregated_df,
            date_columns,
            key="hourly_chart_filtered",
            title="Операции по часам (с примененными фильтрами)",
        )

        # Отображаем график без фильтрации (все дни)
        st.markdown("---")
        _render_chart(
            aggregated_df,
            all_date_columns,
            key="hourly_chart_all",
            title="Операции по часам (все дни без фильтров)",
        )

    except ValueError as e:
        st.error(f"❌ Ошибка: {e}")
    except KeyError as e:
        st.error(
            f"❌ Ошибка: Отсутствуют необходимые колонки в данных. {e}"
        )
    except TypeError as e:
        st.error(f"❌ Ошибка: Неверный тип данных. {e}")
    except Exception as e:
        st.error(f"❌ Неизвестная ошибка при агрегации: {e}")


if __name__ == "__main__":
    main()
