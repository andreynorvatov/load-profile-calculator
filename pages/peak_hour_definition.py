"""
Страница определения пикового часа по операциям.

Отображает сводную таблицу по часам (HOUR) и кодам операций (OPERATION_CODE)
с агрегированным значением OPERATION_COUNT по всем дням.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def _render_charts(pivot_df: pd.DataFrame):
    """
    Отображает графики для визуализации данных.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными.
    """
    st.divider()
    st.subheader("Визуализация")

    # Находим наиболее интенсивные операции по пиковым значениям
    peak_values = pivot_df.max()
    sorted_operations = peak_values.sort_values(ascending=False)
    top_3_ops = sorted_operations.head(3).index.tolist()
    top_1_op = sorted_operations.head(1).index.tolist()

    # Находим пиковые часы для топ операций
    top_3_peak_hours = {op: pivot_df[op].idxmax() for op in top_3_ops}
    top_1_peak_hour = pivot_df[top_1_op[0]].idxmax()

    # Вкладка для разных типов графиков
    tab1, tab2, tab3 = st.tabs(
        ["Профиль по часам", "Тепловая карта", "Пиковые значения"]
    )

    with tab1:
        st.markdown("##### Профиль интенсивности по часам")
        st.caption("Линейный график интенсивности операций по каждому часу")

        # Линейный график по часам для каждой операции
        fig = go.Figure()
        for col in pivot_df.columns:
            fig.add_trace(
                go.Scatter(x=pivot_df.index, y=pivot_df[col], mode="lines", name=col)
            )
        fig.update_layout(
            xaxis_title="Час",
            yaxis_title="Интенсивность",
            xaxis={"tickmode": "linear", "tick0": 0, "dtick": 1},
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # График влияния топ-3 операций
        st.markdown("##### Влияние 3-ех наиболее интенсивных операций на пик-час")
        st.caption(f"Топ-3 операции: {', '.join(top_3_ops)}")

        fig_top3 = go.Figure()
        # Суммарный профиль по всем операциям
        total_profile = pivot_df.sum(axis=1)
        fig_top3.add_trace(
            go.Scatter(
                x=pivot_df.index,
                y=total_profile,
                mode="lines",
                name="Все операции",
                line={"width": 3, "color": "gray"},
            )
        )
        # Профиль для каждой из топ-3 операций
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]
        for i, op in enumerate(top_3_ops):
            fig_top3.add_trace(
                go.Scatter(
                    x=pivot_df.index,
                    y=pivot_df[op],
                    mode="lines",
                    name=op,
                    line={"width": 2, "color": colors[i]},
                )
            )
        # Добавляем вертикальные линии пиковых часов для топ-3 операций
        for i, op in enumerate(top_3_ops):
            peak_hour = top_3_peak_hours[op]
            fig_top3.add_vline(
                x=peak_hour,
                line={"width": 2, "color": colors[i], "dash": "dash"},
            )
        fig_top3.update_layout(
            xaxis_title="Час",
            yaxis_title="Интенсивность",
            xaxis={"tickmode": "linear", "tick0": 0, "dtick": 1},
            hovermode="x unified",
        )
        st.plotly_chart(fig_top3, use_container_width=True)

        st.divider()

        # График влияния топ-1 операции
        st.markdown("##### Влияние топ-1 операции на пик-час")
        st.caption(f"Топ-1 операция: {top_1_op[0]}")

        fig_top1 = go.Figure()
        # Суммарный профиль по всем операциям
        fig_top1.add_trace(
            go.Scatter(
                x=pivot_df.index,
                y=total_profile,
                mode="lines",
                name="Все операции",
                line={"width": 3, "color": "gray"},
            )
        )
        # Профиль для топ-1 операции
        fig_top1.add_trace(
            go.Scatter(
                x=pivot_df.index,
                y=pivot_df[top_1_op[0]],
                mode="lines",
                name=top_1_op[0],
                line={"width": 2, "color": "#d62728"},
            )
        )
        # Добавляем вертикальную линию пикового часа для топ-1 операции
        fig_top1.add_vline(
            x=top_1_peak_hour,
            line={"width": 2, "color": "#d62728", "dash": "dash"},
        )
        fig_top1.update_layout(
            xaxis_title="Час",
            yaxis_title="Интенсивность",
            xaxis={"tickmode": "linear", "tick0": 0, "dtick": 1},
            hovermode="x unified",
        )
        st.plotly_chart(fig_top1, use_container_width=True)

    with tab2:
        st.markdown("##### Тепловая карта интенсивности")
        st.caption("Интенсивность операций по часам (чем темнее, тем выше значение)")

        # Тепловая карта через plotly
        fig = go.Figure(
            data=go.Heatmap(
                z=pivot_df.values,
                x=pivot_df.columns,
                y=pivot_df.index,
                colorscale="YlOrRd",
            )
        )
        fig.update_layout(
            xaxis_title="Операции",
            yaxis_title="Час",
            xaxis={"tickmode": "linear"},
            yaxis={"tickmode": "linear", "tick0": 0, "dtick": 1},
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("##### Пиковые значения по операциям")
        st.caption("Сравнение пиковых значений интенсивности для каждой операции")

        # Столбчатая диаграмма пиковых значений
        peak_values = pivot_df.max()
        fig = go.Figure(data=go.Bar(x=peak_values.index, y=peak_values.values))
        fig.update_layout(
            xaxis_title="Операции",
            yaxis_title="Интенсивность",
            xaxis={"tickmode": "linear"},
        )
        st.plotly_chart(fig, use_container_width=True)


def _init_session_state():
    """Инициализирует переменные сессии для страницы."""
    if "NOT_SUITABLE_DAYS" not in st.session_state:
        st.session_state.NOT_SUITABLE_DAYS = []
    if "AGGREGATION_METHOD" not in st.session_state:
        st.session_state.AGGREGATION_METHOD = "mean"


def _get_filtered_dataframe() -> tuple[pd.DataFrame | None, list[str], int, int]:
    """
    Получает отфильтрованный DataFrame и список доступных дат.

    Returns:
        Кортеж из (DataFrame, доступные даты, all_dates_count, removed_days_count).
        Если DataFrame недоступен, возвращает (None, [], 0, 0).
    """
    if st.session_state.FILTERED_DATAFRAME is None:
        return None, [], 0, 0

    df = st.session_state.FILTERED_DATAFRAME.copy()

    # Получаем список доступных дат (после фильтров Загрузки данных)
    available_dates = sorted(df["DATE"].unique().tolist())

    # Количество дней после фильтров "Загрузки данных" (до NOT_SUITABLE_DAYS)
    removed_days = st.session_state.get("REMOVED_DAYS", [])

    # Количество дней до всех фильтров (из исходных данных)
    all_dates_count = len(st.session_state.get("ALL_UNIQUE_DATES", [])) or len(
        available_dates
    )

    return df, available_dates, all_dates_count, len(removed_days)


def _render_sidebar(
    available_dates: list, all_dates_count: int, removed_days_count: int
):
    """
    Отображает боковую панель с настройками.

    Args:
        available_dates: Список доступных дат (после фильтров "Загрузка данных").
        all_dates_count: Общее количество дат до применения фильтров.
        removed_days_count: Количество дней, исключенных на странице "Загрузка данных".
    """
    with st.sidebar:
        st.header("Настройки")

        # Выбор метода агрегации
        aggregation_method = st.selectbox(
            "Метод агрегации",
            options=["mean", "p90"],
            format_func=lambda x: (
                "Среднее значение" if x == "mean" else "90-й перцентиль"
            ),
            help="Выберите метод агрегации данных по всем дням",
        )
        st.session_state.AGGREGATION_METHOD = aggregation_method

        # Информация о примененных фильтрах
        st.divider()
        st.markdown("##### Фильтры")

        # Считаем количество исключенных дней
        not_suitable_days = st.session_state.get("NOT_SUITABLE_DAYS", [])

        # Преобразуем available_dates к строковому формату для сравнения
        available_dates_str = [
            pd.Timestamp(d).strftime("%Y-%m-%d") for d in available_dates
        ]

        # Находим NOT_SUITABLE_DAYS, которые есть в available_dates
        not_suitable_in_available = [
            d for d in not_suitable_days if d in available_dates_str
        ]
        not_suitable_count = len(not_suitable_in_available)

        # Дней после всех фильтров (для агрегации)
        final_days_count = len(available_dates) - not_suitable_count

        # Исключенные дни на "Загрузка данных"
        excluded_on_upload = all_dates_count - len(available_dates)

        if excluded_on_upload > 0 or not_suitable_count > 0:
            filters_info = []
            if excluded_on_upload > 0:
                if st.session_state.get("REMOVE_WEEKENDS_ENABLED", False):
                    filters_info.append("✓ Выходные дни")
                if removed_days_count > 0:
                    filters_info.append(f"✓ Удалено дней: {removed_days_count}")
            if not_suitable_count > 0:
                filters_info.append(f"✓ Не подходящих дней: {not_suitable_count}")

            st.info(
                "Применены фильтры:\n" + "\n".join(filters_info) + "\n\n"
                f"Доступно дат: {final_days_count} из {all_dates_count}"
            )
        else:
            st.success(f"Все дни участвуют в анализе ({len(available_dates)})")


def _render_peak_hour_table(pivot_df: pd.DataFrame) -> pd.DataFrame:
    """
    Отображает сводную таблицу по часам и операциям.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными.

    Returns:
        Отсортированный DataFrame для дальнейшего использования.
    """
    # Находим пиковый час для каждой операции (максимальное значение по колонке)
    peak_values = pivot_df.max()

    # Сортируем колонки по убыванию пиковых значений
    sorted_columns = peak_values.sort_values(ascending=False).index.tolist()
    sorted_pivot_df = pivot_df[sorted_columns]

    # Форматируем отображение числовых значений
    styled_df = sorted_pivot_df.style.format("{:.2f}")
    st.dataframe(styled_df, use_container_width=True)

    return sorted_pivot_df


def _render_summary_metrics(pivot_df: pd.DataFrame) -> pd.DataFrame:
    """
    Отображает сводные метрики по пиковым часам в виде DataFrame.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными (отсортированный).

    Returns:
        DataFrame со сводными метриками.
    """
    # Находим пиковый час для каждой операции
    peak_hours_info = {}
    for operation in pivot_df.columns:
        peak_hour = pivot_df[operation].idxmax()
        peak_value = pivot_df[operation].max()
        peak_hours_info[operation] = {"hour": peak_hour, "value": peak_value}

    # Находим общий пик-час (час с максимальной интенсивностью по всем операциям)
    # Для этого суммируем значения по всем операциям для каждого часа
    # и находим час с максимальной суммой
    total_by_hour = pivot_df.sum(axis=1)
    overall_peak_hour = total_by_hour.idxmax()

    # Собираем данные для DataFrame
    data = {
        "Пиковый час дня": [
            f"{info['hour']:02d}:00" for info in peak_hours_info.values()
        ],
        "Значение пикового часа дня": [
            f"{info['value']:.2f}" for info in peak_hours_info.values()
        ],
        "Интенсивность в общий пик-час": [
            f"{pivot_df[operation].loc[overall_peak_hour]:.2f}"
            for operation in peak_hours_info
        ],
        "Отклонение, %": [
            (
                (
                    peak_hours_info[operation]["value"]
                    - pivot_df[operation].loc[overall_peak_hour]
                )
                / peak_hours_info[operation]["value"]
                * 100
            )
            if peak_hours_info[operation]["value"] != 0
            else 0.0
            for operation in peak_hours_info
        ],
    }
    metrics_df = pd.DataFrame(data, index=list(peak_hours_info.keys()))
    metrics_df.index.name = "Операция"

    # Сохраняем в сессию
    st.session_state.PEAK_HOUR_METRICS = metrics_df

    st.dataframe(
        metrics_df,
        use_container_width=True,
        column_config={
            "Отклонение, %": st.column_config.NumberColumn(
                "Отклонение, %",
                help="Отклонение интенсивности пик-часа этого дня от интенсивности этого же дня за общий пик час",
                format="%.2f%%",
            ),
        },
    )

    return metrics_df


def main():
    """Основная функция страницы."""
    _init_session_state()

    # Проверяем наличие отфильтрованных данных
    if st.session_state.FILTERED_DATAFRAME is None:
        st.warning(
            "Загрузите данные на странице 'Загрузка данных'",
            icon=":material/brightness_alert:",
        )
        return

    # Получаем отфильтрованный DataFrame
    filtered_df, available_dates, all_dates_count, removed_days_count = (
        _get_filtered_dataframe()
    )

    if filtered_df is None or filtered_df.empty:
        st.warning(
            "Нет данных для отображения после применения фильтров",
            icon=":material/brightness_alert:",
        )
        return

    # Отображаем sidebar с настройками
    _render_sidebar(available_dates, all_dates_count, removed_days_count)

    try:
        with st.spinner("Выполняется агрегация данных..."):
            # Агрегируем данные по часам и операциям с фильтрацией дат
            pivot_df = aggregate_by_hour_and_operation(
                df=filtered_df,
                aggregation=st.session_state.AGGREGATION_METHOD,
                exclude_dates=st.session_state.NOT_SUITABLE_DAYS,
            )

        # Отображаем основную таблицу
        sorted_pivot_df = _render_peak_hour_table(pivot_df)

        # Отображаем сводные метрики
        _render_summary_metrics(sorted_pivot_df)

        # Отображаем графики
        _render_charts(sorted_pivot_df)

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
