"""
Страница "Агрегация" - агрегация данных по часам и дням с использованием pandas.
"""

import streamlit as st
import pandas as pd
from streamlit_app.utils import load_data, validate_data, get_sample_data_path
from src_cli.aggregation import (
    aggregate_by_hour_and_day,
    calculate_daily_statistics,
    get_mean_and_p90,
    find_hours_by_stats,
    get_hourly_values_for_stats
)


def main():
    st.header("🔢 Агрегация данных")
    st.markdown("Агрегация операций по часам и дням с вычислением статистик.")
    
    # Загрузка данных
    st.subheader("1. Загрузка данных")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=['csv'],
            key="agg_uploader"
        )
    
    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        use_sample = st.button("Загрузить тестовые данные", type="secondary", key="agg_sample")
    
    # Определение источника данных
    df = None
    data_source = ""
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file, decimal=',')
            data_source = f"Загружен файл: {uploaded_file.name}"
        except Exception as e:
            st.error(f"Ошибка при чтении файла: {e}")
            return
    elif use_sample:
        sample_path = get_sample_data_path()
        df = load_data(sample_path)
        data_source = f"Тестовые данные: {sample_path}"
    
    if df is None:
        st.info("Пожалуйста, загрузите данные или используйте тестовые.")
        return
    
    st.success(f"✅ {data_source}")
    
    # Валидация
    is_valid, errors = validate_data(df)
    
    if not is_valid:
        st.error("❌ Данные не прошли валидацию:")
        for error in errors:
            st.write(f"- {error}")
        st.warning("Для агрегации необходимы корректные данные.")
        return
    
    # Подготовка данных
    st.subheader("2. Подготовка данных")
    
    with st.expander("🔧 Параметры агрегации", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            date_col = st.selectbox(
                "Колонка с датой",
                options=df.columns,
                index=list(df.columns).index('DATE') if 'DATE' in df.columns else 0,
                key="agg_date_col"
            )
        
        with col2:
            hour_col = st.selectbox(
                "Колонка с часом",
                options=df.columns,
                index=list(df.columns).index('HOUR') if 'HOUR' in df.columns else 0,
                key="agg_hour_col"
            )
        
        with col3:
            value_col = st.selectbox(
                "Колонка для агрегации",
                options=df.select_dtypes(include=['number']).columns.tolist(),
                index=list(df.select_dtypes(include=['number']).columns).index('OPERATION_COUNT') 
                if 'OPERATION_COUNT' in df.columns else 0,
                key="agg_value_col"
            )
    
    # Преобразование типов
    try:
        df[date_col] = pd.to_datetime(df[date_col])
    except Exception as e:
        st.error(f"Не удалось преобразовать колонку '{date_col}' в datetime: {e}")
        return
    
    # Выполнение агрегации
    st.subheader("3. Результаты агрегации")
    
    with st.spinner("Выполняется агрегация..."):
        try:
            pivot_df = aggregate_by_hour_and_day(
                df,
                date_column=date_col,
                hour_column=hour_col,
                value_column=value_col
            )
        except Exception as e:
            st.error(f"Ошибка при агрегации: {e}")
            return
    
    st.success("✅ Агрегация завершена")
    
    # Отображение сводной таблицы
    st.markdown("**Сводная таблица:** часы (строки) × даты (колонки)")
    st.dataframe(pivot_df, use_container_width=True)
    
    # Статистики по дням
    st.subheader("4. Статистики по дням")
    
    try:
        daily_stats = calculate_daily_statistics(pivot_df)
    except Exception as e:
        st.error(f"Ошибка при вычислении статистик: {e}")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Максимальные значения по дням:**")
        st.dataframe(daily_stats, use_container_width=True)
    
    with col2:
        st.markdown("**Среднее и 90-й перцентиль:**")
        try:
            mean_p90 = get_mean_and_p90(daily_stats)
            st.write(f"- **Среднее (mean):** {mean_p90['mean']:.2f}")
            st.write(f"- **90-й перцентиль (p90):** {mean_p90['p90']:.2f}")
        except Exception as e:
            st.warning(f"Не удалось извлечь mean/p90: {e}")
    
    # Поиск часов
    st.subheader("5. Определение часов по статистикам")
    
    try:
        hours = find_hours_by_stats(pivot_df, mean_p90)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Час для среднего значения", hours['mean_hour'] if hours['mean_hour'] is not None else "Не найден")
        with col2:
            st.metric("Час для 90-го перцентиля", hours['p90_hour'] if hours['p90_hour'] is not None else "Не найден")
    except Exception as e:
        st.warning(f"Ошибка при поиске часов: {e}")
        hours = None
        mean_p90 = None
    
    # Значения по часам
    if hours and mean_p90:
        st.subheader("6. Значения операций по найденным часам")
        
        try:
            hourly_values = get_hourly_values_for_stats(pivot_df, hours)
            
            tab1, tab2 = st.tabs([f"Час {hours['mean_hour']}:00 (mean)", f"Час {hours['p90_hour']}:00 (p90)"])
            
            with tab1:
                if hourly_values['mean_hour']:
                    df_mean = pd.DataFrame(
                        list(hourly_values['mean_hour'].items()),
                        columns=['Дата', 'Значение']
                    )
                    df_mean['Дата'] = df_mean['Дата'].dt.strftime('%Y-%m-%d')
                    st.dataframe(df_mean, use_container_width=True, hide_index=True)
                else:
                    st.info("Нет данных для этого часа")
            
            with tab2:
                if hourly_values['p90_hour']:
                    df_p90 = pd.DataFrame(
                        list(hourly_values['p90_hour'].items()),
                        columns=['Дата', 'Значение']
                    )
                    df_p90['Дата'] = df_p90['Дата'].dt.strftime('%Y-%m-%d')
                    st.dataframe(df_p90, use_container_width=True, hide_index=True)
                else:
                    st.info("Нет данных для этого часа")
        except Exception as e:
            st.error(f"Ошибка при получении значений по часам: {e}")
    
    # Экспорт результатов
    st.subheader("7. Экспорт результатов")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Скачать сводную таблицу", type="secondary"):
            csv = pivot_df.to_csv()
            st.download_button(
                label="Подтвердить скачивание",
                data=csv,
                file_name="aggregated_data.csv",
                mime="text/csv",
                key="download_pivot"
            )
    
    with col2:
        if st.button("📥 Скачать статистики по дням", type="secondary"):
            csv_stats = daily_stats.to_csv()
            st.download_button(
                label="Подтвердить скачивание",
                data=csv_stats,
                file_name="daily_statistics.csv",
                mime="text/csv",
                key="download_stats"
            )
    
    with col3:
        if st.button("📥 Скачать исходные данные", type="secondary"):
            csv_original = df.to_csv(index=False)
            st.download_button(
                label="Подтвердить скачивание",
                data=csv_original,
                file_name="original_data.csv",
                mime="text/csv",
                key="download_original"
            )


if __name__ == "__main__":
    main()
