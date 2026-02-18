"""
Страница определения пик-часа по операциям.
"""

import plotly.express as px
import streamlit as st

from src.core.aggregation import aggregate_by_hour_and_operation


def main():
    st.title(":material/stacked_line_chart: Определение пик-часа по операциям")
    st.markdown("---")

    # Проверяем наличие отфильтрованных данных
    if st.session_state.get("FILTERED_DATAFRAME") is None:
        st.warning(
            "Загрузите данные на странице 'Загрузка данных'",
            icon=":material/brightness_alert:",
        )
        return

    df = st.session_state.FILTERED_DATAFRAME

    # ========== НАСТРОЙКИ АГРЕГАЦИИ ==========
    st.subheader("Настройки агрегации")

    col1, col2 = st.columns(2)

    with col1:
        # Выбор метода агрегации
        aggregation_method = st.selectbox(
            "Метод агрегации",
            options=["mean", "p90"],
            format_func=lambda x: (
                "Среднее (mean)" if x == "mean" else "90-й перцентиль (p90)"
            ),
            index=0,
            help="Выберите метод агрегации значений OPERATION_COUNT по часам и операциям",
        )

    with col2:
        # Показываем информацию о данных
        st.metric("Количество записей", f"{len(df):,}")
        if "OPERATION_CODE" in df.columns:
            st.metric("Уникальных операций", f"{df['OPERATION_CODE'].nunique()}")
        else:
            st.metric("Уникальных операций", "N/A")

    # Выполняем агрегацию
    try:
        with st.spinner("Выполняется агрегация по часам и операциям..."):
            aggregated_df = aggregate_by_hour_and_operation(
                df,
                aggregation=aggregation_method,
            )

        # Сохраняем в session_state для возможного последующего использования
        st.session_state.setdefault(
            "AGGREGATED_BY_HOUR_AND_OPERATION", None
        )
        st.session_state.AGGREGATED_BY_HOUR_AND_OPERATION = aggregated_df

        # ========== ОТОБРАЖЕНИЕ РЕЗУЛЬТАТА ==========
        st.markdown("---")
        st.subheader("Результат агрегации")

        st.info(
            f"**Метод агрегации:** "
            f"{'Среднее значение' if aggregation_method == 'mean' else '90-й перцентиль'}.  "
            f"**Час с максимальной общей интенсивностью:** "
            f"{aggregated_df.sum(axis=1).idxmax()}",
            icon=":material/info:",
        )

        # Отображаем датафрейм
        st.dataframe(
            aggregated_df,
            width="stretch",
            height=800,
        )

        # Дополнительная статистика
        st.markdown("---")
        st.subheader("Сводная статистика")

        col1, col2, col3 = st.columns(3)

        with col1:
            # Общее количество операций по всем часам
            total_ops = aggregated_df.sum().sum()
            st.metric("Общее количество операций", f"{total_ops:,.0f}")

        with col2:
            # Час с максимальной суммарной интенсивностью
            hourly_sums = aggregated_df.sum(axis=1)
            peak_hour = hourly_sums.idxmax()
            peak_value = hourly_sums.max()
            st.metric(
                "Пик-час (максимум)", f"{peak_hour}:00", delta=f"{peak_value:,.0f} операций"
            )

        with col3:
            # Количество операций в пиковом часе относительно общего количества
            percentage = (peak_value / total_ops * 100) if total_ops > 0 else 0
            st.metric("Доля пик-часа", f"{percentage:.1f}%")

        # ========== ГРАФИК: ТОП-5 операций по суммарному количеству ==========
        st.markdown("---")
        st.subheader("Топ-5 операций по суммарному количеству")

        # Суммируем операции по кодам
        operation_sums = aggregated_df.sum().sort_values(ascending=False)

        # Берем топ-5
        top_5_ops = operation_sums.head(5)

        # Создаем bar chart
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

        # ========== ГРАФИК: Распределение операций по часам для топ-5 ==========
        st.markdown("---")
        st.subheader("Распределение топ-5 операций по часам")

        # Определяем топ-5 операций
        top_5_codes = top_5_ops.index.tolist()

        # Подготавливаем данные для графика: только топ-5 операций
        chart_data = aggregated_df[top_5_codes].copy()
        chart_data = chart_data.reset_index().melt(
            id_vars=["HOUR"],
            value_vars=top_5_codes,
            var_name="OPERATION_CODE",
            value_name="OPERATION_COUNT",
        )

        # Создаем stacked bar chart
        fig2 = px.bar(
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
        fig2.update_layout(
            xaxis={
                "tickmode": "linear",
                "tick0": 0,
                "dtick": 1,
                "title": "Час",
                "range": [-0.5, 23.5],
            },
            barmode="stack",
        )

        st.plotly_chart(fig2, use_container_width=True)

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
