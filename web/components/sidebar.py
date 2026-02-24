"""
Компоненты боковой панели (sidebar) для фильтрации данных.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

if TYPE_CHECKING:
    pass


def get_unique_operation_codes(df: pd.DataFrame) -> list[str]:
    """
    Получение отсортированного списка уникальных кодов операций.

    Args:
        df: DataFrame с данными

    Returns:
        Отсортированный список уникальных кодов операций
    """
    if "OPERATION_CODE" not in df.columns:
        return []
    return sorted(df["OPERATION_CODE"].dropna().unique().tolist())


def get_unique_dates(df: pd.DataFrame) -> list[str]:
    """
    Получение отсортированного списка уникальных дат в формате YYYY-MM-DD.

    Args:
        df: DataFrame с данными

    Returns:
        Отсортированный список уникальных дат
    """
    if "DATE" not in df.columns:
        return []
    unique_dates = df["DATE"].dropna().dt.date.unique()
    return sorted([d.strftime("%Y-%m-%d") for d in unique_dates])


def get_weekdays_only(dates: list[str]) -> list[str]:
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
        if date_obj.weekday() < 5:
            weekdays.append(date_str)
    return weekdays


def render_filter_sidebar() -> tuple[bool, list[str] | None, list[str] | None]:
    """
    Отображает sidebar с фильтрами данных.

    Returns:
        Кортеж (remove_weekends, removed_operation_codes, removed_days)
    """
    st.sidebar.subheader(":material/instant_mix: Фильтрация данных")

    # Инициализация session state
    st.session_state.setdefault("REMOVE_WEEKENDS_ENABLED", False)
    st.session_state.setdefault("REMOVED_OPERATION_CODES", [])
    st.session_state.setdefault("REMOVED_DAYS", [])

    # Чекбокс для удаления выходных дней
    remove_weekends = st.sidebar.checkbox(
        "Удалить выходные дни",
        value=st.session_state.REMOVE_WEEKENDS_ENABLED,
        key="remove_weekends_cb",
    )

    # Мультиселект для удаления OPERATION_CODE
    removed_operation_codes: list[str] | None = None
    if (
        st.session_state.ROW_DATAFRAME is not None
        and "OPERATION_CODE" in st.session_state.ROW_DATAFRAME.columns
    ):
        unique_codes = sorted(
            st.session_state.ROW_DATAFRAME["OPERATION_CODE"].dropna().unique().tolist()
        )
        removed_operation_codes = st.sidebar.multiselect(
            "Удалить коды операций",
            options=unique_codes,
            default=st.session_state.REMOVED_OPERATION_CODES,
            key="operation_codes_multiselect",
        )

    # Мультиселект для удаления дней
    removed_days: list[str] | None = None
    if (
        st.session_state.ROW_DATAFRAME is not None
        and "DATE" in st.session_state.ROW_DATAFRAME.columns
    ):
        unique_dates = sorted(
            st.session_state.ROW_DATAFRAME["DATE"]
            .dropna()
            .dt.date.unique()
            .strftime("%Y-%m-%d")
        )
        removed_days = st.sidebar.multiselect(
            "Удалить дни",
            options=unique_dates,
            default=st.session_state.REMOVED_DAYS,
            key="days_multiselect",
        )

    return remove_weekends, removed_operation_codes, removed_days
