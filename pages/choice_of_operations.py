"""
Страница выбора операций.

Отображает DataFrame с колонками:
- Операция
- Интенсивность операций (за общий пиковый час)
- % (доля от общей интенсивности)
- Процент нарастающим итогом
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def _init_session_state() -> None:
    """Инициализация session state значениями по умолчанию."""
    defaults = {
        "OPERATION_SELECTION": [],  # Выбранные операции
        "PROFILE_COVERAGE_PERCENT": 98.0,  # Процент покрытия профиля
        "MIN_INTENSITY": 200,  # Минимальная допустимая интенсивность
        "CRITICAL_OPERATIONS": [],  # Критические операции
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _get_peak_hour_data() -> tuple[pd.DataFrame | None, pd.DataFrame | None]:
    """
    Получение данных пикового часа из сессии.

    Returns:
        Кортеж из (pivot_df, metrics_df) или (None, None) если данные недоступны.
    """
    if st.session_state.FILTERED_DATAFRAME is None:
        return None, None

    # Всегда пересчитываем данные на основе текущих фильтров
    try:
        filtered_df = st.session_state.FILTERED_DATAFRAME
        aggregation_method = st.session_state.get("AGGREGATION_METHOD", "mean")
        exclude_dates = st.session_state.get("NOT_SUITABLE_DAYS", [])

        pivot_df = aggregate_by_hour_and_operation(
            df=filtered_df,
            aggregation=aggregation_method,
            exclude_dates=exclude_dates,
        )

        # Находим общий пик-час
        total_by_hour = pivot_df.sum(axis=1)
        overall_peak_hour = total_by_hour.idxmax()

        # Создаем метрики
        data = {
            "Пиковый час дня": [
                f"{pivot_df[operation].idxmax():02d}:00"
                for operation in pivot_df.columns
            ],
            "Значение пикового часа дня": [
                f"{pivot_df[operation].max():.2f}" for operation in pivot_df.columns
            ],
            "Интенсивность в общий пик-час": [
                f"{pivot_df[operation].loc[overall_peak_hour]:.2f}"
                for operation in pivot_df.columns
            ],
        }
        metrics_df = pd.DataFrame(data, index=list(pivot_df.columns))
        metrics_df.index.name = "Операция"

        return pivot_df, metrics_df

    except Exception:
        return None, None


def _build_operations_dataframe(pivot_df: pd.DataFrame) -> pd.DataFrame:
    """
    Построение DataFrame для выбора операций.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными.

    Returns:
        DataFrame с колонками: Операция, Интенсивность операций, %, Процент нарастающим итогом, Профиль.
    """
    # Находим общий пик-час
    total_by_hour = pivot_df.sum(axis=1)
    overall_peak_hour = total_by_hour.idxmax()

    # Получаем интенсивность каждой операции в общий пик-час
    operations_intensity = {}
    for operation in pivot_df.columns:
        operations_intensity[operation] = pivot_df[operation].loc[overall_peak_hour]

    # Создаем DataFrame
    df = pd.DataFrame(
        {
            "Операция": list(operations_intensity.keys()),
            "Интенсивность операций": list(operations_intensity.values()),
        }
    )

    # Сортируем по убыванию интенсивности
    df = df.sort_values("Интенсивность операций", ascending=False).reset_index(
        drop=True
    )

    # Рассчитываем процент от общей интенсивности
    total_intensity = df["Интенсивность операций"].sum()
    df["%"] = (
        (df["Интенсивность операций"] / total_intensity * 100)
        if total_intensity > 0
        else 0.0
    )

    # Рассчитываем процент нарастающим итогом
    df["Процент нарастающим итогом"] = df["%"].cumsum()

    # Определяем попадание в профиль на основе фильтров
    coverage_threshold = st.session_state.PROFILE_COVERAGE_PERCENT
    min_intensity = st.session_state.MIN_INTENSITY
    critical_ops = st.session_state.CRITICAL_OPERATIONS

    df["Профиль"] = df.apply(
        lambda row: (
            (row["Процент нарастающим итогом"] <= coverage_threshold)
            and (row["Интенсивность операций"] >= min_intensity)
            or (row["Операция"] in critical_ops)
        ),
        axis=1,
    )

    # Форматируем числовые колонки
    df["Интенсивность операций"] = df["Интенсивность операций"].round(2)
    df["%"] = df["%"].round(2)
    df["Процент нарастающим итогом"] = df["Процент нарастающим итогом"].round(2)

    # Сохраняем список операций, попавших в профиль
    st.session_state.PROFILE_OPERATIONS = df[df["Профиль"]]["Операция"].tolist()

    return df


def _render_sidebar(operations_list: list[str]) -> None:
    """
    Отображение боковой панели с настройками.

    Args:
        operations_list: Список всех операций для выбора критических.
    """
    with st.sidebar:
        st.header("Настройки профиля")

        # Процент покрытия профиля
        st.number_input(
            "Процент покрытия профиля, %",
            min_value=0.0,
            max_value=100.0,
            value=st.session_state.PROFILE_COVERAGE_PERCENT,
            step=1.0,
            key="profile_coverage_input",
            on_change=lambda: st.session_state.update(
                {"PROFILE_COVERAGE_PERCENT": st.session_state.profile_coverage_input}
            ),
            help="Максимальный процент нарастающего итога, при котором операция попадает в профиль",
        )

        # Минимальная интенсивность
        st.number_input(
            "Минимальная интенсивность",
            min_value=0,
            max_value=1000000,
            value=st.session_state.MIN_INTENSITY,
            step=50,
            key="min_intensity_input",
            on_change=lambda: st.session_state.update(
                {"MIN_INTENSITY": st.session_state.min_intensity_input}
            ),
            help="Минимальная допустимая интенсивность операции для попадания в профиль",
        )

        st.divider()
        st.markdown("##### Критические операции")
        st.caption(
            "Операции, которые всегда попадают в профиль независимо от настроек выше"
        )

        # Выбор критических операций
        st.multiselect(
            "Выберите критические операции",
            options=operations_list,
            default=st.session_state.CRITICAL_OPERATIONS,
            key="critical_operations_multiselect",
            on_change=lambda: st.session_state.update(
                {
                    "CRITICAL_OPERATIONS": st.session_state.critical_operations_multiselect
                }
            ),
            help="Эти операции будут включены в профиль независимо от интенсивности и процента покрытия",
        )


def _render_operations_table(operations_df: pd.DataFrame) -> None:
    """
    Отображение таблицы операций.

    Args:
        operations_df: DataFrame с данными операций.
    """
    st.subheader("Выбор операций")
    st.caption(
        "Данные за общий пиковый час. Выберите операции для дальнейшего анализа."
    )

    # Применяем стилизацию для выделения ячеек
    def highlight_intensity(col: pd.Series) -> list[str]:
        """Выделение ячеек интенсивности, соответствующих минимальному порогу."""
        return [
            "background-color: #d4edda" if v >= st.session_state.MIN_INTENSITY else ""
            for v in col
        ]

    def highlight_cumulative_pct(col: pd.Series) -> list[str]:
        """Выделение ячеек нарастающего итога, соответствующих порогу покрытия."""
        return [
            "background-color: #d4edda"
            if v <= st.session_state.PROFILE_COVERAGE_PERCENT
            else ""
            for v in col
        ]

    # Применяем стилизацию
    styled_df = (
        operations_df.style.apply(
            highlight_intensity, subset=["Интенсивность операций"]
        )
        .apply(highlight_cumulative_pct, subset=["Процент нарастающим итогом"])
        .format(
            {
                "Интенсивность операций": "{:.2f}",
                "%": "{:.2f}%",
                "Процент нарастающим итогом": "{:.2f}%",
            }
        )
    )

    # Отображаем таблицу
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
    )


def _render_selection_widget(operations_df: pd.DataFrame) -> None:
    """
    Отображение виджета выбора операций.

    Args:
        operations_df: DataFrame с данными операций.
    """
    st.divider()
    st.subheader("Выберите операции")

    operations_list = operations_df["Операция"].tolist()

    selected_operations = st.multiselect(
        "Операции для анализа",
        options=operations_list,
        default=st.session_state.OPERATION_SELECTION,
        key="operation_selection_multiselect",
        help="Выберите одну или несколько операций для дальнейшего анализа",
    )

    # Сохраняем выбор в сессию
    st.session_state.OPERATION_SELECTION = selected_operations

    # Отображаем информацию о выборе
    if selected_operations:
        st.success(f"Выбрано операций: {len(selected_operations)}")
    else:
        st.info("Выберите операции для продолжения работы")


def _render_summary_chart(pivot_df: pd.DataFrame, operations_df: pd.DataFrame) -> None:
    """
    Отображение сводного графика по выбранным операциям.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными.
        operations_df: DataFrame с данными операций.
    """
    if not st.session_state.OPERATION_SELECTION:
        return

    st.divider()
    st.subheader("Профиль выбранных операций")

    selected_ops = st.session_state.OPERATION_SELECTION

    # Фильтруем данные по выбранным операциям
    filtered_ops_df = operations_df[operations_df["Операция"].isin(selected_ops)]

    # Отображаем статистику по выбранным операциям
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Количество операций",
            len(selected_ops),
        )

    with col2:
        total_pct = filtered_ops_df["%"].sum()
        st.metric(
            "Общая доля, %",
            f"{total_pct:.1f}%",
        )

    with col3:
        cumulative_pct = filtered_ops_df["Процент нарастающим итогом"].max()
        st.metric(
            "Нарастающий итог, %",
            f"{cumulative_pct:.1f}%",
        )

    # График профиля по часам для выбранных операций
    st.markdown("##### Профиль интенсивности по часам")

    import plotly.graph_objects as go

    fig = go.Figure()

    # Добавляем трассы для выбранных операций
    colors = [
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#d62728",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#7f7f7f",
        "#bcbd22",
        "#17becf",
    ]

    for i, operation in enumerate(selected_ops):
        if operation in pivot_df.columns:
            color = colors[i % len(colors)]
            fig.add_trace(
                go.Scatter(
                    x=pivot_df.index,
                    y=pivot_df[operation],
                    mode="lines",
                    name=operation,
                    line={"width": 2, "color": color},
                )
            )

    fig.update_layout(
        xaxis_title="Час",
        yaxis_title="Интенсивность",
        xaxis={"tickmode": "linear", "tick0": 0, "dtick": 1},
        hovermode="x unified",
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
        },
    )

    st.plotly_chart(fig, use_container_width=True)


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

    # Получаем данные пикового часа
    pivot_df, metrics_df = _get_peak_hour_data()

    if pivot_df is None or pivot_df.empty:
        st.warning(
            "Нет данных для отображения после применения фильтров",
            icon=":material/brightness_alert:",
        )
        return

    # Строим DataFrame для выбора операций
    operations_df = _build_operations_dataframe(pivot_df)

    # Отображаем сайдбар с настройками
    _render_sidebar(operations_df["Операция"].tolist())

    # Отображаем таблицу операций
    _render_operations_table(operations_df)

    # Отображаем виджет выбора операций
    _render_selection_widget(operations_df)

    # Отображаем график по выбранным операциям
    _render_summary_chart(pivot_df, operations_df)


if __name__ == "__main__":
    main()
