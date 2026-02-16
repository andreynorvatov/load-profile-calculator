"""
Страница "Обзор данных" - базовая информация о загруженном наборе данных.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_app.utils import load_data, validate_data, get_sample_data_path


def main():
    st.header("📊 Обзор данных")
    st.markdown("На этой странице представлена базовая информация о загруженных данных.")
    
    # Загрузка данных
    st.subheader("1. Загрузка данных")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=['csv'],
            help="Файл должен содержать колонки: OPERATION_CODE, OPERATION_COUNT, DATE, HOUR"
        )
    
    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        use_sample = st.button("Загрузить тестовые данные", type="secondary")
    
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
    
    # Если данные не загружены, показываем информацию и завершаем
    if df is None:
        st.info("Пожалуйста, загрузите данные или используйте тестовые.")
        st.markdown("""
        **Ожидаемый формат данных:**
        - `OPERATION_CODE` - код операции (строка)
        - `OPERATION_COUNT` - количество операций (число)
        - `DATE` - дата (формат: ДД.ММ.ГГГГ)
        - `HOUR` - час (0-23)
        """)
        return
    
    # Отображаем источник данных
    st.success(f"✅ {data_source}")
    
    # Валидация данных
    st.subheader("2. Валидация данных")
    is_valid, errors = validate_data(df)
    
    if is_valid:
        st.success("✅ Данные прошли валидацию")
    else:
        st.error("❌ Обнаружены проблемы с данными:")
        for error in errors:
            st.write(f"- {error}")
        st.warning("Некоторые функции могут работать некорректно. Рекомендуется исправить данные.")
    
    # Базовая статистика
    st.subheader("3. Основная информация")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Всего записей", len(df))
    
    with col2:
        unique_dates = df['DATE'].nunique() if 'DATE' in df.columns else 0
        st.metric("Уникальных дат", unique_dates)
    
    with col3:
        unique_operations = df['OPERATION_CODE'].nunique() if 'OPERATION_CODE' in df.columns else 0
        st.metric("Уникальных операций", unique_operations)
    
    with col4:
        total_ops = df['OPERATION_COUNT'].sum() if 'OPERATION_COUNT' in df.columns else 0
        st.metric("Общее количество операций", f"{total_ops:,.0f}")
    
    # Показать данные
    st.subheader("4. Данные")
    
    tab1, tab2 = st.tabs(["📋 Первые строки", "📊 Статистика"])
    
    with tab1:
        st.dataframe(df.head(100), use_container_width=True)
        st.caption(f"Показано первые 100 строк из {len(df)}")
    
    with tab2:
        if not df.empty:
            # Статистика по числовым колонкам
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                st.write("**Числовые колонки:**")
                st.dataframe(df[numeric_cols].describe().T, use_container_width=True)
            
            # Статистика по категориальным колонкам
            cat_cols = df.select_dtypes(include=['object', 'string']).columns
            if len(cat_cols) > 0:
                st.write("**Категориальные колонки:**")
                stats_list = []
                for col in cat_cols:
                    stats_list.append({
                        'Колонка': col,
                        'Уникальных значений': df[col].nunique(),
                        'Наиболее частые': df[col].mode().iloc[0] if not df[col].mode().empty else '-'
                    })
                st.dataframe(pd.DataFrame(stats_list), use_container_width=True, hide_index=True)
    
    # Распределение по часам
    if 'HOUR' in df.columns and 'OPERATION_COUNT' in df.columns:
        st.subheader("5. Распределение операций по часам")
        
        hourly_agg = df.groupby('HOUR')['OPERATION_COUNT'].sum().reset_index()
        
        fig = px.bar(
            hourly_agg,
            x='HOUR',
            y='OPERATION_COUNT',
            title='Суммарное количество операций по часам',
            labels={'HOUR': 'Час', 'OPERATION_COUNT': 'Количество операций'}
        )
        fig.update_layout(xaxis=dict(tickmode='linear', dtick=1))
        st.plotly_chart(fig, use_container_width=True)
    
    # Распределение по датам
    if 'DATE' in df.columns and 'OPERATION_COUNT' in df.columns:
        st.subheader("6. Распределение операций по датам")
        
        daily_agg = df.groupby('DATE')['OPERATION_COUNT'].sum().reset_index()
        daily_agg = daily_agg.sort_values('DATE')
        
        fig = px.line(
            daily_agg,
            x='DATE',
            y='OPERATION_COUNT',
            title='Количество операций по датам',
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
