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
        st.warning("Загрузите данные на странице 'Загрузка данных'", icon=":material/brightness_alert:")
        return
    
    df = st.session_state.FILTRED_DATAFRAME
    
    # Инициализируем session state для хранения агрегированного датафрейма
    st.session_state.setdefault("AGGREGATED_DATAFRAME", None)
    # Инициализируем session state для хранения дат, которые нужно исключить из графика
    st.session_state.setdefault("NOT_SUITABLE_DAYS", [])
    st.session_state.setdefault("prev_exclude_all_outside_range", False)
    st.session_state.setdefault("EXCLUDE_ALL_ENABLED", False)
   
    # Выполняем агрегацию
    try:
        with st.spinner("Выполняется агрегация данных..."):
            aggregated_df = aggregate_by_hour_and_day(df)        
       
        # Сохраняем агрегированный датафрейм в session_state
        st.session_state.AGGREGATED_DATAFRAME = aggregated_df

        # Вычисляем статистику для определения неподходящих дней
        peak_hour_data = get_peak_hour(aggregated_df)
        aggregated_stats_from_pivot = get_aggregated_stats_from_pivot(aggregated_df, peak_hour_data)
        min_max_from_aggregated_stats = get_min_max_from_aggregated_stats(aggregated_stats_from_pivot)
        mi = min_max_from_aggregated_stats.get("Интенсивность в итоговый пик-час (ср.знач.)").get("min")
        mx = min_max_from_aggregated_stats.get("Интенсивность в итоговый пик-час (ср.знач.)").get("max")
        days_with_peak_hour_outside_range = get_days_with_peak_hour_outside_range(aggregated_stats_from_pivot, mi, mx)

        # ========== SIDEBAR: Фильтрация дат для графика ==========
        st.sidebar.subheader(":material/instant_mix: Фильтрация данных")
        
        # Чекбокс для автоматического исключения всех неподходящих дней
        exclude_all = st.sidebar.checkbox(
            "Исключить неподходящие дни",
            value=st.session_state.EXCLUDE_ALL_ENABLED,
            key="exclude_all_outside_range_cb"
        )
        
        # Синхронизируем состояние
        if exclude_all != st.session_state.EXCLUDE_ALL_ENABLED:
            st.session_state.EXCLUDE_ALL_ENABLED = exclude_all
        
        # Если чекбокс был активирован (изменился с False на True)
        if st.session_state.EXCLUDE_ALL_ENABLED and not st.session_state.prev_exclude_all_outside_range:
            # Преобразуем days_with_peak_hour_outside_range в строки YYYY-MM-DD
            outside_days_as_strings = []
            for day in days_with_peak_hour_outside_range:
                if isinstance(day, pd.Timestamp):
                    outside_days_as_strings.append(day.strftime('%Y-%m-%d'))
                else:
                    outside_days_as_strings.append(str(day))
            # Объединяем с текущим NOT_SUITABLE_DAYS, убирая дубликаты и сортируя
            new_excluded = sorted(set(st.session_state.NOT_SUITABLE_DAYS + outside_days_as_strings))
            if new_excluded != st.session_state.NOT_SUITABLE_DAYS:
                st.session_state.NOT_SUITABLE_DAYS = new_excluded
                # Синхронизируем с мультиселектом (обновляем его состояние в session_state)
                st.session_state.exclude_days_multiselect = new_excluded
                # Обновляем предыдущее состояние перед rerun
                st.session_state.prev_exclude_all_outside_range = st.session_state.EXCLUDE_ALL_ENABLED
                st.rerun()
            else:
                st.session_state.prev_exclude_all_outside_range = st.session_state.EXCLUDE_ALL_ENABLED
        else:
            st.session_state.prev_exclude_all_outside_range = st.session_state.EXCLUDE_ALL_ENABLED
        
        # Получаем список дат (колонок) из aggregated_df, исключая статистические колонки
        date_columns = [col for col in aggregated_df.columns if col not in ['Ср.знач', '90%', 'Процентное распределение']]
        
        # Преобразуем даты в строки для отображения в мультиселекте
        # aggregated_df колонки с датами могут быть Timestamp или строки в формате YYYY-MM-DD
        available_dates = []
        for col in date_columns:
            if isinstance(col, pd.Timestamp):
                available_dates.append(col.strftime('%Y-%m-%d'))
            else:
                available_dates.append(str(col))
        
        # Сортируем даты
        available_dates.sort()
        
        # Очищаем NOT_SUITABLE_DAYS от невалидных значений (если дат нет в available_dates)
        valid_not_suitable = [d for d in st.session_state.NOT_SUITABLE_DAYS if d in available_dates]
        if valid_not_suitable != st.session_state.NOT_SUITABLE_DAYS:
            st.session_state.NOT_SUITABLE_DAYS = valid_not_suitable
        
        # Мультиселект для выбора дат, которые нужно исключить из графика
        selected_dates = st.sidebar.multiselect(
            "Исключить дни из графика",
            options=available_dates,
            default=st.session_state.NOT_SUITABLE_DAYS,
            key="exclude_days_multiselect",
            help="Исключенные дни бут удалены с графика и из дальнейшего расчета"
        )
        
        # Если выбор изменился, обновляем session_state и перерисовываем
        if selected_dates != st.session_state.NOT_SUITABLE_DAYS:
            st.session_state.NOT_SUITABLE_DAYS = selected_dates
            st.rerun()
        
        # ========== ОТОБРАЖЕНИЕ АГРЕГИРОВАННОГО ДАТАФРЕЙМА ==========
        st.markdown("##### Агрегированные данные (по часам и дням)")
        st.dataframe(
            aggregated_df,
            width="stretch",
            # height=900  # Фиксируем высоту для отображения всех 24 строк
        )
        
        # Создание линейчатого графика для всех дней
        st.markdown("---")
        st.markdown("##### Распределение операций по часам (все дни)")        
       
        st.dataframe(
            aggregated_stats_from_pivot,
            width="stretch",
        )
        
        st.text(min_max_from_aggregated_stats)
        st.text(days_with_peak_hour_outside_range)
        
        # ========== Отрисовка графика ==========
        
        # Фильтруем только колонки с датами (исключаем статистические колонки и даты из NOT_SUITABLE_DAYS)
        all_date_columns = [col for col in aggregated_df.columns if col not in ['Ср.знач', '90%', 'Процентное распределение']]
        date_columns = []
        for col in all_date_columns:
            # Преобразуем колонку в строку YYYY-MM-DD для сравнения с NOT_SUITABLE_DAYS
            if isinstance(col, pd.Timestamp):
                col_str = col.strftime('%Y-%m-%d')
            else:
                col_str = str(col)
            # Включаем только те даты, которые не в списке исключенных
            if col_str not in st.session_state.NOT_SUITABLE_DAYS:
                date_columns.append(col)
        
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
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Нет данных для построения графика")
            
            
        # ========== Дополнительная статистика ==========
        st.markdown("---")
        st.subheader("Статистика по часам")
        
        col1, col2 = st.columns(2)
        with col1:
            # Считаем статистику только по отфильтрованным дням (date_columns)
            if date_columns:
                total_operations = aggregated_df[date_columns].sum().sum()
                avg_daily_total = aggregated_df[date_columns].sum().mean()
            else:
                total_operations = 0
                avg_daily_total = 0
            st.metric("Общее количество операций", f"{total_operations:,.0f}")
            st.metric("Пик-час (ср.знач.)", f"{peak_hour_data.get("mean").get("hour")}")
            
        with col2:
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
