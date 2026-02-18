"""
Компоненты для отрисовки графиков.
"""

import pandas as pd
import plotly.express as px
import streamlit as st


def render_hourly_chart(
    aggregated_df: pd.DataFrame,
    excluded_days: list[str],
    title: str = "Операции по часам для каждого дня",
) -> None:
    """
    Отрисовывает линейный график распределения операций по часам.

    Args:
        aggregated_df: DataFrame с агрегированными данными (часы в строках, даты в колонках)
        excluded_days: Список дат для исключения из графика (формат YYYY-MM-DD)
        title: Заголовок графика
    """
    # Фильтруем колонки с датами, исключая статистические и excluded_days
    stat_cols = ["Ср.знач", "90%", "Процентное распределение"]
    date_columns = []
    for col in aggregated_df.columns:
        if col in stat_cols:
            continue
        col_str = (
            col.strftime("%Y-%m-%d") if isinstance(col, pd.Timestamp) else str(col)
        )
        if col_str not in excluded_days:
            date_columns.append(col)

    if not date_columns:
        st.info("Нет данных для построения графика")
        return

    # Преобразуем в long format
    chart_data = aggregated_df[date_columns].reset_index()
    chart_data_melted = pd.melt(
        chart_data,
        id_vars=["HOUR"],
        value_vars=date_columns,
        var_name="Дата",
        value_name="Количество операций",
    )
    chart_data_melted["HOUR"] = chart_data_melted["HOUR"].astype(int)

    # Создаем график
    fig = px.line(
        chart_data_melted,
        x="HOUR",
        y="Количество операций",
        color="Дата",
        title=title,
        labels={"HOUR": "Час", "Количество операций": "Количество операций"},
        height=600,
        markers=True,
    )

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

    st.plotly_chart(fig, use_container_width=True)


def render_operation_chart(
    aggregated_df: pd.DataFrame,
    top_n: int = 5,
    title: str = "Распределение топ-{top_n} операций по часам",
) -> None:
    """
    Отрисовывает stacked bar chart для топ-N операций.

    Args:
        aggregated_df: DataFrame с агрегацией по часам и операциям
        top_n: Количество топ-операций для отображения
        title: Шаблон заголовка графика
    """
    # Определяем топ-N операций по сумме
    operation_sums = aggregated_df.sum().sort_values(ascending=False)
    top_ops = operation_sums.head(top_n)

    # Подготавливаем данные
    chart_data = aggregated_df[top_ops.index.tolist()].copy()
    chart_data = chart_data.reset_index().melt(
        id_vars=["HOUR"],
        value_vars=top_ops.index.tolist(),
        var_name="OPERATION_CODE",
        value_name="OPERATION_COUNT",
    )

    # Создаем stacked bar chart
    fig = px.bar(
        chart_data,
        x="HOUR",
        y="OPERATION_COUNT",
        color="OPERATION_CODE",
        title=title.format(top_n=top_n),
        labels={"HOUR": "Час", "OPERATION_COUNT": "Количество операций"},
        height=500,
    )

    fig.update_layout(
        xaxis={
            "tickmode": "linear",
            "tick0": 0,
            "dtick": 1,
            "title": "Час",
            "range": [-0.5, 23.5],
        },
        barmode="stack",
    )

    st.plotly_chart(fig, use_container_width=True)
