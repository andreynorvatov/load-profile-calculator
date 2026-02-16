"""
Страница "Детальный анализ" - углубленный анализ данных с фильтрацией и сравнением.
"""

import streamlit as st
import pandas as pd
import numpy as np
from streamlit_app.utils import load_data, validate_data, get_sample_data_path


def main():
    st.header("📋 Детальный анализ")
    st.markdown("Углубленный анализ данных с фильтрацией, сравнением и дополнительными метриками.")
    
    # Загрузка данных
    st.subheader("1. Загрузка данных")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=['csv'],
            key="detail_uploader"
        )
    
    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        use_sample = st.button("Загрузить тестовые данные", type="secondary", key="detail_sample")
    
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
    
    # Преобразование типов
    if 'DATE' in df.columns:
        try:
            df['DATE'] = pd.to_datetime(df['DATE'])
        except Exception as e:
            st.warning(f"Не удалось преобразовать DATE: {e}")
    
    # Валидация
    is_valid, errors = validate_data(df)
    
    if not is_valid:
        st.warning("⚠️ Обнаружены проблемы с данными:")
        for error in errors:
            st.write(f"- {error}")
    
    # Фильтрация данных
    st.subheader("2. Фильтрация данных")
    
    with st.expander("🔧 Настройки фильтров", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'DATE' in df.columns:
                min_date = df['DATE'].min()
                max_date = df['DATE'].max()
                
                date_range = st.date_input(
                    "Диапазон дат",
                    value=[min_date, max_date],
                    min_value=min_date,
                    max_value=max_date,
                    key="detail_date_range"
                )
                if len(date_range) == 2:
                    start_date, end_date = date_range
                else:
                    start_date, end_date = min_date, max_date
            else:
                start_date = end_date = None
        
        with col2:
            if 'HOUR' in df.columns:
                hour_min = int(df['HOUR'].min())
                hour_max = int(df['HOUR'].max())
                
                hour_range = st.slider(
                    "Диапазон часов",
                    min_value=hour_min,
                    max_value=hour_max,
                    value=(hour_min, hour_max),
                    key="detail_hour_range"
                )
                start_hour, end_hour = hour_range
            else:
                start_hour = end_hour = None
        
        with col3:
            if 'OPERATION_CODE' in df.columns:
                all_operations = df['OPERATION_CODE'].unique().tolist()
                selected_operations = st.multiselect(
                    "Операции (оставьте пустым для всех)",
                    options=all_operations,
                    default=[],
                    key="detail_operations"
                )
            else:
                selected_operations = []
    
    # Применение фильтров
    filtered_df = df.copy()
    
    if 'DATE' in filtered_df.columns and start_date and end_date:
        filtered_df = filtered_df[
            (filtered_df['DATE'] >= pd.to_datetime(start_date)) &
            (filtered_df['DATE'] <= pd.to_datetime(end_date))
        ]
    
    if 'HOUR' in filtered_df.columns and start_hour is not None and end_hour is not None:
        filtered_df = filtered_df[
            (filtered_df['HOUR'] >= start_hour) &
            (filtered_df['HOUR'] <= end_hour)
        ]
    
    if 'OPERATION_CODE' in filtered_df.columns and selected_operations:
        filtered_df = filtered_df[filtered_df['OPERATION_CODE'].isin(selected_operations)]
    
    st.info(f"📊 После фильтрации осталось {len(filtered_df)} записей из {len(df)}")
    
    # Анализ отфильтрованных данных
    st.subheader("3. Результаты анализа")
    
    if filtered_df.empty:
        st.warning("⚠️ После применения фильтров данных не осталось. Измените параметры фильтрации.")
        return
    
    # Основные метрики
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Записей", len(filtered_df))
    
    with col2:
        unique_dates = filtered_df['DATE'].nunique() if 'DATE' in filtered_df.columns else 0
        st.metric("Уникальных дат", unique_dates)
    
    with col3:
        total_ops = filtered_df['OPERATION_COUNT'].sum() if 'OPERATION_COUNT' in filtered_df.columns else 0
        st.metric("Всего операций", f"{total_ops:,.0f}")
    
    with col4:
        avg_per_record = total_ops / len(filtered_df) if len(filtered_df) > 0 else 0
        st.metric("Среднее на запись", f"{avg_per_record:.2f}")
    
    # Дополнительные метрики
    st.markdown("**Расширенные метрики:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if 'OPERATION_CODE' in filtered_df.columns:
            unique_ops = filtered_df['OPERATION_CODE'].nunique()
            st.metric("Уникальных операций", unique_ops)
    
    with col2:
        if 'HOUR' in filtered_df.columns:
            active_hours = filtered_df['HOUR'].nunique()
            st.metric("Активных часов", active_hours)
    
    with col3:
        if 'OPERATION_COUNT' in filtered_df.columns:
            median_ops = filtered_df['OPERATION_COUNT'].median()
            st.metric("Медиана операций", f"{median_ops:.2f}")
    
    # Таблица отфильтрованных данных
    st.subheader("4. Отфильтрованные данные")
    
    tab1, tab2, tab3 = st.tabs(["📋 Данные", "📊 Агрегация по часам", "📈 Агрегация по датам"])
    
    with tab1:
        st.dataframe(filtered_df, use_container_width=True, height=400)
    
    with tab2:
        if 'HOUR' in filtered_df.columns and 'OPERATION_COUNT' in filtered_df.columns:
            hourly_agg = filtered_df.groupby('HOUR').agg({
                'OPERATION_COUNT': ['sum', 'mean', 'median', 'count']
            }).round(2)
            hourly_agg.columns = ['Сумма', 'Среднее', 'Медиана', 'Кол-во записей']
            hourly_agg = hourly_agg.sort_index()
            st.dataframe(hourly_agg, use_container_width=True)
        else:
            st.info("Недостаточно данных для агрегации по часам")
    
    with tab3:
        if 'DATE' in filtered_df.columns and 'OPERATION_COUNT' in filtered_df.columns:
            daily_agg = filtered_df.groupby('DATE').agg({
                'OPERATION_COUNT': ['sum', 'mean', 'median', 'count']
            }).round(2)
            daily_agg.columns = ['Сумма', 'Среднее', 'Медиана', 'Кол-во записей']
            daily_agg = daily_agg.sort_index()
            st.dataframe(daily_agg, use_container_width=True)
        else:
            st.info("Недостаточно данных для агрегации по датам")
    
    # Анализ операций
    if 'OPERATION_CODE' in filtered_df.columns and 'OPERATION_COUNT' in filtered_df.columns:
        st.subheader("5. Анализ операций")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Топ-10 операций по количеству:**")
            top_ops = filtered_df.groupby('OPERATION_CODE')['OPERATION_COUNT'].sum().nlargest(10)
            st.dataframe(top_ops, use_container_width=True)
        
        with col2:
            st.markdown("**Распределение операций (Pareto):**")
            total = top_ops.sum()
            pareto = pd.DataFrame({
                'OPERATION_CODE': top_ops.index,
                'COUNT': top_ops.values,
                'PERCENT': (top_ops.values / total * 100).round(2),
                'CUMSUM_PERCENT': (top_ops.values.cumsum() / total * 100).round(2)
            })
            st.dataframe(pareto, use_container_width=True, hide_index=True)
        
        # Pareto chart
        st.markdown("**Pareto Chart:**")
        fig_data = pd.DataFrame({
            'Операция': pareto['OPERATION_CODE'],
            'Кумулятивный процент': pareto['CUMSUM_PERCENT']
        })
        fig = px.bar(
            pareto,
            x='OPERATION_CODE',
            y='PERCENT',
            title='Pareto анализ операций',
            labels={'OPERATION_CODE': 'Операция', 'PERCENT': 'Процент от общего'}
        )
        fig.add_scatter(
            x=pareto['OPERATION_CODE'],
            y=pareto['CUMSUM_PERCENT'],
            mode='lines+markers',
            name='Кумулятивный %',
            yaxis='y2'
        )
        fig.update_layout(
            yaxis2=dict(
                title='Кумулятивный процент',
                overlaying='y',
                side='right',
                range=[0, 100]
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Сравнение периодов
    st.subheader("6. Сравнение периодов")
    
    if 'DATE' in filtered_df.columns and 'OPERATION_COUNT' in filtered_df.columns:
        # Разделим данные на две половины по времени
        mid_date = filtered_df['DATE'].median()
        
        first_period = filtered_df[filtered_df['DATE'] <= mid_date]
        second_period = filtered_df[filtered_df['DATE'] > mid_date]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Первый период** (до {mid_date.strftime('%Y-%m-%d') if pd.notna(mid_date) else 'N/A'})")
            if not first_period.empty:
                st.write(f"- Записей: {len(first_period)}")
                st.write(f"- Операций: {first_period['OPERATION_COUNT'].sum():,.0f}")
                st.write(f"- Среднее: {first_period['OPERATION_COUNT'].mean():.2f}")
            else:
                st.info("Нет данных")
        
        with col2:
            st.markdown(f"**Второй период** (после {mid_date.strftime('%Y-%m-%d') if pd.notna(mid_date) else 'N/A'})")
            if not second_period.empty:
                st.write(f"- Записей: {len(second_period)}")
                st.write(f"- Операций: {second_period['OPERATION_COUNT'].sum():,.0f}")
                st.write(f"- Среднее: {second_period['OPERATION_COUNT'].mean():.2f}")
            else:
                st.info("Нет данных")
        
        # Сравнительный график
        if not first_period.empty and not second_period.empty:
            st.markdown("**Сравнение распределений по часам:**")
            
            first_hourly = first_period.groupby('HOUR')['OPERATION_COUNT'].sum()
            second_hourly = second_period.groupby('HOUR')['OPERATION_COUNT'].sum()
            
            comparison_df = pd.DataFrame({
                'Первый период': first_hourly,
                'Второй период': second_hourly
            }).fillna(0)
            
            fig = px.bar(
                comparison_df,
                barmode='group',
                title='Сравнение операций по часам между периодами',
                labels={'value': 'Количество операций', 'HOUR': 'Час'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Выявление аномалий
    st.subheader("7. Выявление аномалий")
    
    if 'OPERATION_COUNT' in filtered_df.columns:
        # Простой метод: Z-score
        mean_val = filtered_df['OPERATION_COUNT'].mean()
        std_val = filtered_df['OPERATION_COUNT'].std()
        threshold = 3
        
        anomalies = filtered_df[
            np.abs((filtered_df['OPERATION_COUNT'] - mean_val) / std_val) > threshold
        ]
        
        if not anomalies.empty:
            st.warning(f"⚠️ Обнаружено {len(anomalies)} потенциальных аномалий (Z-score > {threshold})")
            st.dataframe(anomalies, use_container_width=True)
        else:
            st.success("✅ Аномалий не обнаружено")
    
    # Экспорт отфильтрованных данных
    st.subheader("8. Экспорт")
    
    if st.button("📥 Скачать отфильтрованные данные", type="secondary"):
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Подтвердить скачивание",
            data=csv,
            file_name="filtered_data.csv",
            mime="text/csv",
            key="download_filtered"
        )


if __name__ == "__main__":
    main()
