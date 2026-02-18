"""
Компоненты для отображения метрик.
"""

import pandas as pd
import streamlit as st


def render_metric_cards(
    total_operations: int,
    avg_daily: float,
    peak_hour_mean: int,
    peak_hour_p90: int,
) -> None:
    """
    Отображает карточки с основными метриками.

    Args:
        total_operations: Общее количество операций
        avg_daily: Среднее количество операций в день
        peak_hour_mean: Пик-час по среднему значению
        peak_hour_p90: Пик-час по 90-му перцентилю
    """
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Общее количество операций", f"{total_operations:,.0f}")
        st.metric("Пик-час (ср.знач.)", f"{peak_hour_mean}:00")

    with col2:
        st.metric("Среднее количество операций в день", f"{avg_daily:,.0f}")
        st.metric("Пик-час (90 персентиль)", f"{peak_hour_p90}:00")


def render_summary_stats(aggregated_df: pd.DataFrame) -> None:
    """
    Отображает сводную статистику по агрегированным данным.

    Args:
        aggregated_df: DataFrame с агрегацией по часам и операциям
    """
    col1, col2, col3 = st.columns(3)

    with col1:
        total_ops = aggregated_df.sum().sum()
        st.metric("Общее количество операций", f"{total_ops:,.0f}")

    with col2:
        hourly_sums = aggregated_df.sum(axis=1)
        peak_hour = hourly_sums.idxmax()
        peak_value = hourly_sums.max()
        st.metric(
            "Пик-час (максимум)", f"{peak_hour}:00", delta=f"{peak_value:,.0f} операций"
        )

    with col3:
        total = aggregated_df.sum().sum()
        percentage = (peak_value / total * 100) if total > 0 else 0
        st.metric("Доля пик-часа", f"{percentage:.1f}%")
