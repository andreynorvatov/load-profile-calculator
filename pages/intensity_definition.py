"""
Страница определения интенсивности операций.

Отображает DataFrame со списком операций из st.session_state.PROFILE_OPERATIONS,
в шапке часы, значения интенсивности из данных пикового часа.
Ячейки с максимальным значением в строке выделяются светлым цветом.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def _init_session_state() -> None:
    """Инициализация session state значениями по умолчанию."""
    defaults = {
        "PROFILE_START_HOUR": 0,
        "PROFILE_END_HOUR": 23,
        "ROUND_TO_INTEGER": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _get_intensity_data() -> pd.DataFrame | None:
    """
    Получение данных интенсивности для операций из профиля.

    Returns:
        Pivot DataFrame с интенсивностью операций по часам (операции в индексе, часы в колонках) или None.
    """
    if st.session_state.FILTERED_DATAFRAME is None:
        return None

    # Проверяем наличие списка операций из профиля
    profile_operations = st.session_state.get("PROFILE_OPERATIONS", [])
    if not profile_operations:
        return None

    try:
        filtered_df = st.session_state.FILTERED_DATAFRAME
        aggregation_method = st.session_state.get("AGGREGATION_METHOD", "mean")
        exclude_dates = st.session_state.get("NOT_SUITABLE_DAYS", [])

        # Агрегируем данные по часам и операциям
        pivot_df = aggregate_by_hour_and_operation(
            df=filtered_df,
            aggregation=aggregation_method,
            exclude_dates=exclude_dates,
        )

        # Фильтруем только операции из профиля
        available_ops = [op for op in profile_operations if op in pivot_df.columns]
        if not available_ops:
            return None

        # Транспонируем: операции в индексе (строки), часы в колонках
        result_df = pivot_df[available_ops].T
        result_df.index.name = "Операция"

        return result_df

    except Exception:
        return None


def _render_sidebar() -> None:
    """Отображение боковой панели с настройками."""
    with st.sidebar:
        st.header("Настройки профиля")

        # Выбор диапазона часов для профиля
        start_hour, end_hour = st.slider(
            "Диапазон часов профиля",
            min_value=0,
            max_value=23,
            value=(
                st.session_state.PROFILE_START_HOUR,
                st.session_state.PROFILE_END_HOUR,
            ),
            help="Выберите диапазон часов, покрываемый профилем",
        )

        st.session_state.PROFILE_START_HOUR = start_hour
        st.session_state.PROFILE_END_HOUR = end_hour

        # Чекбокс для округления до целого
        st.checkbox(
            "Округлить до целого",
            value=st.session_state.ROUND_TO_INTEGER,
            key="round_to_integer_cb",
            help="Округлять значения интенсивности до целых чисел",
        )

        st.session_state.ROUND_TO_INTEGER = st.session_state.round_to_integer_cb


def _render_intensity_table(display_df: pd.DataFrame) -> None:
    """
    Отображает таблицу интенсивности операций по часам с выделением максимальных значений.

    Args:
        display_df: DataFrame с операциями в индексе и часами в колонках.
    """
    st.subheader("Интенсивность операций по часам")
    st.caption(
        "Таблица показывает интенсивность каждой операции по часам. "
        "Ячейки с максимальным значением в строке выделены светлым цветом. "
        "Часы вне диапазона профиля закрашены светло-серым."
    )

    # Получаем диапазон часов из сессии
    start_hour = st.session_state.PROFILE_START_HOUR
    end_hour = st.session_state.PROFILE_END_HOUR

    # Переименовываем колонки: 0 -> "00:00", 1 -> "01:00", и т.д.
    renamed_df = display_df.rename(
        columns={col: f"{col:02d}:00" for col in display_df.columns}
    )

    # Функция для выделения максимальных значений в строке
    def highlight_max_in_row(row: pd.Series) -> list[str]:
        """Выделяет ячейки с максимальным значением в строке."""
        max_val = row.max()
        return [
            "background-color: #fff3cd" if v == max_val and v > 0 else "" for v in row
        ]

    # Функция для закрашивания колонок вне диапазона профиля
    def highlight_outside_range(df: pd.DataFrame) -> pd.DataFrame:
        """Закрашивает светло-серым колонки вне диапазона профиля."""
        styles = pd.DataFrame(
            "",
            index=df.index,
            columns=df.columns,
        )
        for col in df.columns:
            # Извлекаем час из названия колонки (например, "05:00" -> 5)
            hour = int(col.split(":")[0])
            if hour < start_hour or hour > end_hour:
                styles[col] = "background-color: #e0e0e0"
        return styles

    # Применяем стилизацию
    styled_df = renamed_df.style.apply(highlight_max_in_row, axis=1)
    styled_df = styled_df.apply(highlight_outside_range, axis=None)
    styled_df = styled_df.format("{:.2f}")

    # Отображаем таблицу
    st.dataframe(
        styled_df,
        width="stretch",
    )


def _render_profile_table(display_df: pd.DataFrame) -> None:
    """
    Отображает таблицу профиля с максимальными значениями в диапазоне и % от профиля.

    Args:
        display_df: DataFrame с операциями в индексе и часами в колонках.
    """
    st.subheader("Профиль")
    st.caption(
        "Максимальная интенсивность каждой операции в выбранном диапазоне часов. "
        "% от профиля — доля операции от суммы всех максимальных интенсивностей."
    )

    # Получаем диапазон часов из сессии
    start_hour = st.session_state.PROFILE_START_HOUR
    end_hour = st.session_state.PROFILE_END_HOUR
    round_to_integer = st.session_state.ROUND_TO_INTEGER

    # Фильтруем колонки по диапазону часов
    filtered_cols = [col for col in display_df.columns if start_hour <= col <= end_hour]

    if not filtered_cols:
        st.warning("Нет данных в выбранном диапазоне часов")
        return

    filtered_df = display_df[filtered_cols]

    # Находим максимальное значение для каждой операции в диапазоне
    max_intensity = filtered_df.max(axis=1)

    # Округляем до целого если нужно
    if round_to_integer:
        max_intensity = max_intensity.round()

    # Создаем DataFrame профиля
    profile_data = pd.DataFrame(
        {
            "Операция": max_intensity.index,
            "Макс. интенсивность за указанный диапазон": max_intensity.values,
        }
    )

    # Рассчитываем % от профиля
    total_intensity = max_intensity.sum()
    if total_intensity > 0:
        profile_data["% от профиля"] = (max_intensity / total_intensity * 100).values
    else:
        profile_data["% от профиля"] = 0.0

    # Сортируем по убыванию интенсивности
    profile_data = profile_data.sort_values(
        "Макс. интенсивность за указанный диапазон", ascending=False
    ).reset_index(drop=True)

    # Сохраняем в сессию
    st.session_state.PROFILE_INTENSITY_DF = profile_data

    # Форматируем и отображаем
    intensity_format = "{:.0f}" if round_to_integer else "{:.2f}"
    st.dataframe(
        profile_data.style.format(
            {
                "Макс. интенсивность за указанный диапазон": intensity_format,
                "% от профиля": "{:.2f}%",
            }
        ),
        width="stretch",
        hide_index=True,
    )


def main():
    """Основная функция страницы."""
    _init_session_state()

    # Проверяем наличие данных
    if st.session_state.FILTERED_DATAFRAME is None:
        st.warning(
            "Загрузите данные на странице 'Загрузка данных'",
            icon=":material/brightness_alert:",
        )
        return

    # Проверяем наличие списка операций из профиля
    profile_operations = st.session_state.get("PROFILE_OPERATIONS", [])
    if not profile_operations:
        st.warning(
            "Определите операции на странице 'Выбор операций'",
            icon=":material/brightness_alert:",
        )
        return

    # Получаем данные интенсивности
    intensity_df = _get_intensity_data()

    if intensity_df is None or intensity_df.empty:
        st.warning(
            "Нет данных для отображения после применения фильтров",
            icon=":material/brightness_alert:",
        )
        return

    # Отображаем сайдбар с настройками
    _render_sidebar()

    # Отображаем таблицу интенсивности
    _render_intensity_table(intensity_df)

    # Отображаем таблицу профиля
    _render_profile_table(intensity_df)


if __name__ == "__main__":
    main()
