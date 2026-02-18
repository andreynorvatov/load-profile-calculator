"""
Страница определения пикового часа по операциям.

Отображает сводную таблицу по часам (HOUR) и кодам операций (OPERATION_CODE)
с агрегированным значением OPERATION_COUNT по всем дням.
"""

import pandas as pd
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def _init_session_state():
    """Инициализирует переменные сессии для страницы."""
    if "NOT_SUITABLE_DAYS" not in st.session_state:
        st.session_state.NOT_SUITABLE_DAYS = []
    if "AGGREGATION_METHOD" not in st.session_state:
        st.session_state.AGGREGATION_METHOD = "mean"


def _get_filtered_dataframe() -> tuple[st.DataFrame | None, list[str], int, int]:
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
    all_dates_count = len(st.session_state.get("ALL_UNIQUE_DATES", [])) or len(available_dates)

    return df, available_dates, all_dates_count, len(removed_days)


def _render_sidebar(available_dates: list, all_dates_count: int, removed_days_count: int):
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
            format_func=lambda x: "Среднее значение" if x == "mean" else "90-й перцентиль",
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
        not_suitable_in_available = [d for d in not_suitable_days if d in available_dates_str]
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


def _render_peak_hour_table(pivot_df: st.DataFrame) -> st.DataFrame:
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


def _render_summary_metrics(pivot_df: st.DataFrame):
    """
    Отображает сводные метрики по пиковым часам в виде DataFrame.

    Args:
        pivot_df: Pivot DataFrame с агрегированными данными (отсортированный).
    """
    # Находим пиковый час для каждой операции
    peak_hours_info = {}
    for operation in pivot_df.columns:
        peak_hour = pivot_df[operation].idxmax()
        peak_value = pivot_df[operation].max()
        peak_hours_info[operation] = {"hour": peak_hour, "value": peak_value}

    # Собираем данные для DataFrame
    data = {
        "Пиковый час": [f"{info['hour']:02d}:00" for info in peak_hours_info.values()],
        "Пиковое значение": [f"{info['value']:.2f}" for info in peak_hours_info.values()],
    }
    metrics_df = pd.DataFrame(data, index=list(peak_hours_info.keys()))
    metrics_df.index.name = "Операция"

    st.dataframe(metrics_df, use_container_width=True)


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
    filtered_df, available_dates, all_dates_count, removed_days_count = _get_filtered_dataframe()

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
