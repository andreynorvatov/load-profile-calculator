"""
Страница загрузки и фильтрации данных.
"""

from __future__ import annotations

import random

import pandas as pd
import streamlit as st

from src.config import REQUIRED_COLUMNS
from src.core.filtering import remove_days
from src.core.filtering import remove_operation_codes
from src.core.filtering import remove_weekends
from src.core.reader import read_uploaded_file


def _init_session_state() -> None:
    """Инициализация session state значениями по умолчанию."""
    defaults = {
        "ROW_DATAFRAME": None,  # Исходные данные до фильтрации
        "ROW_DATA_FILENAME": "",  # Имя загруженного файла
        "FILTERED_DATAFRAME": None,  # Данные после применения всех фильтров
        "REMOVE_WEEKENDS_ENABLED": False,  # Флаг удаления выходных дней
        "REMOVED_OPERATION_CODES": [],  # Список кодов операций для удаления
        "REMOVED_DAYS": [],  # Список дат для удаления
        "UNIQUE_OPERATION_CODES": None,  # Кэш уникальных кодов операций
        "ALL_UNIQUE_DATES": None,  # Кэш всех уникальных дат (включая выходные)
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _generate_sample_data(n_rows: int = 1000) -> pd.DataFrame:
    """
    Генерация тестовых данных.

    Args:
        n_rows: Количество строк для генерации

    Returns:
        DataFrame с тестовыми данными
    """
    dates = pd.date_range(
        start="2026-01-01", periods=60, freq="D"
    )
    operation_codes = [f"OP_{i:03d}" for i in range(1, 21)]
    hours = list(range(24))

    data = {
        "DATE": [
            dates[i] for i in random.choices(range(len(dates)), k=n_rows)
        ],
        "HOUR": [random.choice(hours) for _ in range(n_rows)],
        "OPERATION_CODE": [
            random.choice(operation_codes) for _ in range(n_rows)
        ],
        "OPERATION_COUNT": [
            random.randint(1, 500) for _ in range(n_rows)
        ],
    }

    df = pd.DataFrame(data)
    df = df[REQUIRED_COLUMNS]
    return df


def _get_unique_operation_codes(df: pd.DataFrame) -> list[str]:
    """Получение отсортированного списка уникальных кодов операций."""
    if "OPERATION_CODE" not in df.columns:
        return []
    return sorted(df["OPERATION_CODE"].dropna().unique().tolist())


def _get_unique_dates(df: pd.DataFrame) -> list[str]:
    """Получение отсортированного списка уникальных дат в формате YYYY-MM-DD."""
    if "DATE" not in df.columns:
        return []
    unique_dates = df["DATE"].dropna().dt.date.unique()
    return sorted([d.strftime("%Y-%m-%d") for d in unique_dates])


def _get_weekdays_only(dates: list[str]) -> list[str]:
    """
    Фильтрация списка дат, оставляя только будние дни (пн-пт).

    Args:
        dates: Список дат в формате YYYY-MM-DD

    Returns:
        Список дат без выходных (суббота и воскресенье)
    """
    weekdays = []
    for date_str in dates:
        date_obj = pd.to_datetime(date_str)
        # В pandas: понедельник=0, воскресенье=6
        # Выходные: суббота (5) и воскресенье (6)
        if date_obj.weekday() < 5:
            weekdays.append(date_str)
    return weekdays


def _validate_multiselect_state(
    widget_key: str, valid_options: list
) -> None:
    """
    Очистка состояния виджета multiselect от невалидных значений.

    Args:
        widget_key: Ключ виджета в session state
        valid_options: Список валидных значений
    """
    if widget_key not in st.session_state:
        return

    current_val = st.session_state[widget_key]
    if isinstance(current_val, list):
        valid_val = [v for v in current_val if v in valid_options]
        if valid_val != current_val:
            st.session_state[widget_key] = valid_val


def _apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Применение всех активных фильтров к DataFrame.

    Args:
        df: Исходный DataFrame

    Returns:
        Отфильтрованный DataFrame
    """
    result = df
    filters_applied = []

    if st.session_state.REMOVE_WEEKENDS_ENABLED:
        result = remove_weekends(result)
        filters_applied.append("weekends")

    if st.session_state.REMOVED_OPERATION_CODES:
        result = remove_operation_codes(
            result, st.session_state.REMOVED_OPERATION_CODES
        )
        filters_applied.append("operation_codes")

    if st.session_state.REMOVED_DAYS:
        result = remove_days(result, st.session_state.REMOVED_DAYS)
        filters_applied.append("days")

    return result


def _render_upload_section() -> None:
    """Отображение секции загрузки данных."""
    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=["csv"],
            key="agg_uploader",
        )

    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        if st.button(
            "Загрузить тестовые данные", type="secondary", key="agg_sample"
        ):
            _handle_sample_data()

    if uploaded_file is not None:
        _handle_file_upload(uploaded_file)


def _handle_file_upload(uploaded_file) -> None:
    """
    Обработка загрузки файла.

    Args:
        uploaded_file: Загруженный файл
    """
    if uploaded_file.name == st.session_state.ROW_DATA_FILENAME:
        return

    try:
        st.session_state.ROW_DATAFRAME, st.session_state.ROW_DATA_FILENAME = (
            read_uploaded_file(uploaded_file)
        )
        st.session_state.FILTERED_DATAFRAME = st.session_state.ROW_DATAFRAME
        _reset_filters()
        st.session_state.UNIQUE_OPERATION_CODES = None
        st.session_state.ALL_UNIQUE_DATES = None
    except Exception as e:
        st.error(f"Ошибка при загрузке данных: {e}")


def _handle_sample_data() -> None:
    """Обработка кнопки загрузки тестовых данных."""
    if st.session_state.ROW_DATAFRAME is not None:
        return

    with st.spinner("Генерация тестовых данных..."):
        st.session_state.ROW_DATAFRAME = _generate_sample_data()
        st.session_state.ROW_DATA_FILENAME = "Тестовые данные"
        st.session_state.FILTERED_DATAFRAME = st.session_state.ROW_DATAFRAME
        _reset_filters()
        st.session_state.UNIQUE_OPERATION_CODES = None
        st.session_state.ALL_UNIQUE_DATES = None
        st.rerun()


def _reset_filters() -> None:
    """Сброс всех фильтров к значениям по умолчанию."""
    st.session_state.REMOVE_WEEKENDS_ENABLED = False
    st.session_state.REMOVED_OPERATION_CODES = []
    st.session_state.REMOVED_DAYS = []
    st.session_state.ALL_UNIQUE_DATES = None


def _render_filters() -> None:
    """Отображение панели фильтров в sidebar."""
    st.sidebar.subheader(":material/instant_mix: Фильтрация данных")

    # Фильтр выходных дней
    st.sidebar.checkbox(
        "Удалить выходные дни",
        value=st.session_state.REMOVE_WEEKENDS_ENABLED,
        key="remove_weekends_cb",
        on_change=_on_filter_change,
        kwargs={"filter_type": "weekends"},
    )

    # Фильтр кодов операций
    if st.session_state.UNIQUE_OPERATION_CODES is None:
        st.session_state.UNIQUE_OPERATION_CODES = _get_unique_operation_codes(
            st.session_state.ROW_DATAFRAME
        )

    unique_ops = st.session_state.UNIQUE_OPERATION_CODES
    _validate_multiselect_state(
        "operation_codes_multiselect", unique_ops
    )

    valid_default_codes = [
        code
        for code in st.session_state.REMOVED_OPERATION_CODES
        if code in unique_ops
    ]

    st.sidebar.multiselect(
        "Удалить коды операций",
        options=unique_ops,
        default=valid_default_codes,
        key="operation_codes_multiselect",
        on_change=_on_filter_change,
        kwargs={"filter_type": "operation_codes"},
    )

    # Фильтр дней
    if st.session_state.ALL_UNIQUE_DATES is None:
        st.session_state.ALL_UNIQUE_DATES = _get_unique_dates(
            st.session_state.ROW_DATAFRAME
        )

    all_unique_dates = st.session_state.ALL_UNIQUE_DATES

    # Если включено удаление выходных, исключаем их из списка дней
    if st.session_state.REMOVE_WEEKENDS_ENABLED:
        unique_dates = _get_weekdays_only(all_unique_dates)
    else:
        unique_dates = all_unique_dates

    _validate_multiselect_state("days_multiselect", unique_dates)

    valid_default_days = [
        d for d in st.session_state.REMOVED_DAYS if d in unique_dates
    ]

    st.sidebar.multiselect(
        "Удалить дни",
        options=unique_dates,
        default=valid_default_days,
        key="days_multiselect",
        on_change=_on_filter_change,
        kwargs={"filter_type": "days"},
    )


def _on_filter_change(filter_type: str) -> None:
    """
    Обработчик изменений фильтров.

    Args:
        filter_type: Тип изменившегося фильтра
    """
    if filter_type == "weekends":
        st.session_state.REMOVE_WEEKENDS_ENABLED = st.session_state[
            "remove_weekends_cb"
        ]
    elif filter_type == "operation_codes":
        st.session_state.REMOVED_OPERATION_CODES = st.session_state[
            "operation_codes_multiselect"
        ]
    elif filter_type == "days":
        st.session_state.REMOVED_DAYS = st.session_state["days_multiselect"]

    try:
        st.session_state.FILTERED_DATAFRAME = _apply_filters(
            st.session_state.ROW_DATAFRAME
        )
    except Exception as e:
        st.error(f"Ошибка при применении фильтров: {e}")
        _reset_filters()


def _get_dataframe_stats(df: pd.DataFrame) -> dict:
    """
    Получение статистики по DataFrame.

    Args:
        df: DataFrame для анализа

    Returns:
        Словарь со статистикой
    """
    min_date = df["DATE"].min()
    max_date = df["DATE"].max()

    days_count = df["DATE"].dt.date.nunique()

    min_date_str = (
        min_date.strftime("%d.%m.%Y") if pd.notna(min_date) else "N/A"
    )
    max_date_str = (
        max_date.strftime("%d.%m.%Y") if pd.notna(max_date) else "N/A"
    )

    return {
        "rows": len(df),
        "unique_operation_codes": df["OPERATION_CODE"].nunique(),
        "date_range": f"{min_date_str}-{max_date_str}",
        "days": days_count,
    }


def _render_data_stats() -> None:
    """Отображение статистики по данным до и после фильтрации."""
    row_df = st.session_state.ROW_DATAFRAME
    filtered_df = st.session_state.FILTERED_DATAFRAME

    row_stats = _get_dataframe_stats(row_df)
    filtered_stats = _get_dataframe_stats(filtered_df)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**До фильтрации**")
        st.caption(
            f"Строк: {row_stats['rows']:,}\n\n"
            f"Уникальных кодов операций: {row_stats['unique_operation_codes']}\n\n"
            f"Диапазон дат: {row_stats['date_range']}\n\n"
            f"Дней: {row_stats['days']}"
        )

    with col2:
        st.markdown("**После фильтрации**")
        st.caption(
            f"Строк: {filtered_stats['rows']:,}\n\n"
            f"Уникальных кодов операций: {filtered_stats['unique_operation_codes']}\n\n"
            f"Диапазон дат: {filtered_stats['date_range']}\n\n"
            f"Дней: {filtered_stats['days']}"
        )


def _render_data_table() -> None:
    """Отображение таблицы с данными."""
    st.dataframe(
        st.session_state.FILTERED_DATAFRAME,
        width="stretch",
        hide_index=True,
        column_config={
            "DATE": st.column_config.DateColumn(format="DD.MM.YYYY")
        },
    )


def main():
    _init_session_state()

    _render_upload_section()

    if st.session_state.ROW_DATAFRAME is not None:
        _render_filters()

    if st.session_state.FILTERED_DATAFRAME is not None:
        _render_data_stats()
        _render_data_table()
    else:
        st.info("Загрузите данные или используйте тестовые.")


if __name__ == "__main__":
    main()
