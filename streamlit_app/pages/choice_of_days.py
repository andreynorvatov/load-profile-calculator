import streamlit as st
import pandas as pd
import sys
import plotly.express as px
from pathlib import Path

# Добавляем родительскую директорию в путь для импортов
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.aggregation import aggregate_by_hour_and_day, get_peak_hour, get_aggregated_stats_from_pivot, get_min_max_from_aggregated_stats, get_days_with_peak_hour_outside_range


def main():
    
    # ========== Агрегация данных ==========
    
    # Проверяем наличие отфильтрованных данных
    if st.session_state.FILTRED_DATAFRAME is None:
        st.warning("⚠️ Пожалуйста, загрузите данные на странице 'Загрузка данных'")
        return
    
    df = st.session_state.FILTRED_DATAFRAME
    
    # Инициализируем session state для хранения агрегированного датафрейма
    st.session_state.setdefault("AGGREGATED_DATAFRAME", None)    
   
    # Выполняем агрегацию
    try:
        with st.spinner("Выполняется агрегация данных..."):
            aggregated_df = aggregate_by_hour_and_day(df)        
       
        # Сохраняем агрегированный датафрейм в session_state
        st.session_state.AGGREGATED_DATAFRAME = aggregated_df

        # Отображаем агрегированный датафрейм (24 строки - часы 0-23)
        st.dataframe(
            aggregated_df,
            width="stretch",
            # height=900  # Фиксируем высоту для отображения всех 24 строк
        )
        
        # Создание линейчатого графика для всех дней
        st.markdown("---")
        st.subheader("📊 Распределение операций по часам (все дни)")        
       
        # Вычисление пик-часа и интенсивности в пи-час
        peak_hour_data = get_peak_hour(aggregated_df)

        aggregated_stats_from_pivot = get_aggregated_stats_from_pivot(aggregated_df, peak_hour_data)
        st.dataframe(
            aggregated_stats_from_pivot,
            width="stretch",
        )
        
        min_max_from_aggregated_stats = get_min_max_from_aggregated_stats(aggregated_stats_from_pivot)
        st.text(min_max_from_aggregated_stats)
        
        mi = min_max_from_aggregated_stats.get("Интенсивность в итоговый пик-час (ср.знач.)").get("min")
        mx = min_max_from_aggregated_stats.get("Интенсивность в итоговый пик-час (ср.знач.)").get("max")
        days_with_peak_hour_outside_range = get_days_with_peak_hour_outside_range(aggregated_stats_from_pivot, mi, mx)
        st.text(days_with_peak_hour_outside_range)
        
        # ========== Отрисовка графика ==========
        
        # Фильтруем только колонки с датами (исключаем статистические колонки)
        date_columns = [col for col in aggregated_df.columns if col not in ['Ср.знач', '90%', 'Процентное распределение']]
        
        if len(date_columns) > 0:
            # Подготавливаем данные для графика: преобразуем из wide в long format
            chart_data = aggregated_df[date_columns].reset_index()
            chart_data_melted = pd.melt(
                chart_data,
                id_vars=['HOUR'],
                value_vars=date_columns,
                var_name='Дата',
                value_name='Количество операций'
            )
            
            # Преобразуем HOUR в целые числа для корректного отображения
            chart_data_melted['HOUR'] = chart_data_melted['HOUR'].astype(int)
            
            # Создаем линейный график для всех дней
            fig = px.line(
                chart_data_melted,
                x='HOUR',
                y='Количество операций',
                color='Дата',
                title='Операции по часам для каждого дня',
                labels={'HOUR': 'Час', 'Количество операций': 'Количество операций'},
                height=600,
                markers=True  # Показываем маркеры в точках данных
            )
            
            # Настраиваем отображение
            fig.update_layout(
                xaxis=dict(
                    tickmode='linear',
                    tick0=0,
                    dtick=1,
                    title='Час',
                    range=[-0.5, 23.5]  # Явно задаем диапазон от 0 до 23
                ),
                yaxis_title='Количество операций',
                legend_title='Дата',
                hovermode='x unified'
            )
            
            # Отображаем график
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Нет данных для построения графика")
            
            
        # ========== Дополнительная статистика ==========
        st.markdown("---")
        st.subheader("Статистика по часам")
        
        col1, col2 = st.columns(2)
        with col1:
            total_operations = aggregated_df.drop(columns=["Ср.знач", "90%"]).sum().sum()
            st.metric("Общее количество операций", f"{total_operations:,.0f}")
            st.metric("Пик-час (ср.знач.)", f"{peak_hour_data.get("mean").get("hour")}")
            
        with col2:
            avg_daily_total = aggregated_df.drop(columns=["Ср.знач", "90%"]).sum().mean()
            st.metric("Среднее количество операций в день", f"{avg_daily_total:,.0f}")     
            st.metric("Пик-час (90 персентиль)", f"{peak_hour_data.get("90_pct").get("hour")}")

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
