"""
Страница определения пик-часа по операциям.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def _init_session_state() -> None:
    """Инициализация session state значениями по умолчанию."""
    st.session_state.setdefault("AGGREGATED_BY_HOUR_AND_OPERATION", None)
    st.session_state.setdefault("AGGREGATION_METHOD", "mean")


def _render_aggregation_settings() -> str:
    """
    Отображение настроек агрегации в sidebar.

    Returns:
        Выбранный метод агрегации
    """
    with st.sidebar:
        st.subheader("Настройки агрегации")

        aggregation_method = st.selectbox(
            "Метод агрегации",
            options=["mean", "p90"],
            format_func=lambda x: (
                "Среднее (mean)" if x == "mean" else "90-й перцентиль (p90)"
            ),
            index=0 if st.session_state.AGGREGATION_METHOD == "mean" else 1,
            help="Выберите метод агрегации значений OPERATION_COUNT по часам и операциям",
            key="aggregation_method_select",
        )

    return aggregation_method


def _perform_aggregation(aggregation_method: str) -> None:
    """
    Выполнение агрегации и сохранение результата.

    Args:
        aggregation_method: Метод агрегации (mean/p90)
    """
    with st.spinner("Выполняется агрегация по часам и операциям..."):
        aggregated_df = aggregate_by_hour_and_operation(
            st.session_state.FILTERED_DATAFRAME,
            aggregation=aggregation_method,
        )

    st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION = aggregated_df
    st.session_state.AGGREGATION_METHOD = aggregation_method


def _render_aggregation_result() -> None:
    """Отображение результата агрегации."""
    aggregated_df = st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION
    aggregation_method = st.session_state.AGGREGATION_METHOD

    # Находим час с максимальной общей интенсивностью
    peak_hour = aggregated_df.sum(axis=1).idxmax()

    # Сортируем колонки по убыванию значений в строке пикового часа
    sorted_columns = aggregated_df.loc[peak_hour].sort_values(ascending=False).index.tolist()
    sorted_df = aggregated_df[sorted_columns]

    st.info(
        f"**Метод агрегации:** "
        f"{'Среднее значение' if aggregation_method == 'mean' else '90-й перцентиль'}.  "
        f"**Час с максимальной общей интенсивностью:** "
        f"{peak_hour}",
        icon=":material/info:",
    )

    st.dataframe(
        sorted_df,
        width="stretch",
        height=800,
    )


def _get_aggregation_stats(
    aggregated_df,
) -> tuple[float, float, int, float]:
    """
    Получение статистики агрегации.

    Args:
        aggregated_df: DataFrame с агрегированными данными

    Returns:
        Кортеж (total_ops, peak_hour, peak_value, percentage)
    """
    total_ops = aggregated_df.sum().sum()
    hourly_sums = aggregated_df.sum(axis=1)
    peak_hour = hourly_sums.idxmax()
    peak_value = hourly_sums.max()
    percentage = (peak_value / total_ops * 100) if total_ops > 0 else 0

    return total_ops, peak_hour, peak_value, percentage


def _render_summary_stats() -> None:
    """Отображение сводной статистики."""
    aggregated_df = st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION

    st.markdown("---")
    st.subheader("Сводная статистика")

    total_ops, peak_hour, peak_value, percentage = _get_aggregation_stats(
        aggregated_df
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Общее количество операций", f"{total_ops:,.0f}")

    with col2:
        st.metric(
            "Пик-час (максимум)",
            f"{peak_hour}:00",
            delta=f"{peak_value:,.0f} операций",
        )

    with col3:
        st.metric("Доля пик-часа", f"{percentage:.1f}%")


def _render_top5_operations_chart() -> None:
    """Отображение графика топ-5 операций по суммарному количеству."""
    aggregated_df = st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION

    st.markdown("---")
    st.subheader("Топ-5 операций по суммарному количеству")

    operation_sums = aggregated_df.sum().sort_values(ascending=False)
    top_5_ops = operation_sums.head(5)

    fig = px.bar(
        x=top_5_ops.index,
        y=top_5_ops.values,
        labels={"x": "Код операции", "y": "Количество операций"},
        title="Топ-5 операций по суммарному количеству",
        text=top_5_ops.values,
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(height=400, showlegend=False)

    st.plotly_chart(fig, use_container_width=True)


def _render_top5_hourly_distribution_chart() -> None:
    """Отображение графика распределения топ-5 операций по часам."""
    aggregated_df = st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION

    st.markdown("---")
    st.subheader("Распределение топ-5 операций по часам")

    operation_sums = aggregated_df.sum().sort_values(ascending=False)
    top_5_codes = operation_sums.head(5).index.tolist()

    chart_data = aggregated_df[top_5_codes].copy()
    chart_data = chart_data.reset_index().melt(
        id_vars=["HOUR"],
        value_vars=top_5_codes,
        var_name="OPERATION_CODE",
        value_name="OPERATION_COUNT",
    )

    fig = px.bar(
        chart_data,
        x="HOUR",
        y="OPERATION_COUNT",
        color="OPERATION_CODE",
        title="Распределение топ-5 операций по часам",
        labels={
            "HOUR": "Час",
            "OPERATION_COUNT": "Количество операций",
        },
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


def main():
    _init_session_state()

    if st.session_state.get("FILTERED_DATAFRAME") is None:
        st.warning(
            "Загрузите данные на странице 'Загрузка данных'",
            icon=":material/brightness_alert:",
        )
        return

    selected_method = _render_aggregation_settings()

    # Проверяем, нужно ли пересчитывать агрегацию
    is_cached = (
        st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION is not None
        and selected_method == st.session_state.AGGREGATION_METHOD
    )

    try:
        if not is_cached:
            _perform_aggregation(selected_method)

        _render_aggregation_result()
        _render_summary_stats()
        _render_top5_operations_chart()
        _render_top5_hourly_distribution_chart()
    except ValueError as e:
        st.error(f"❌ Ошибка: {e}")
    except KeyError as e:
        st.error(f"❌ Ошибка: Отсутствуют необходимые колонки в данных. {e}")
    except TypeError as e:
        st.error(f"❌ Ошибка: Неверный тип данных. {e}")
    except Exception as e:
        st.error(f"❌ Неизвестная ошибка при агрегации: {e}")


if __name__ == "__main__":
    main()
