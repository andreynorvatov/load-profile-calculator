"""
Страница "Визуализация" - графическое представление данных.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from streamlit_app.utils import load_data, validate_data, get_sample_data_path


def main():
    st.header("📈 Визуализация данных")
    st.markdown("Графическое представление данных с использованием Plotly и Seaborn.")
    
    # Загрузка данных
    st.subheader("1. Загрузка данных")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=['csv'],
            key="viz_uploader"
        )
    
    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        use_sample = st.button("Загрузить тестовые данные", type="secondary", key="viz_sample")
    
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
    
    # Преобразование DATE в datetime если нужно
    if 'DATE' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['DATE']):
        try:
            df['DATE'] = pd.to_datetime(df['DATE'])
        except Exception as e:
            st.warning(f"Не удалось преобразовать колонку DATE в datetime: {e}")
    
    # Валидация
    is_valid, errors = validate_data(df)
    
    if not is_valid:
        st.warning("⚠️ Обнаружены проблемы с данными. Некоторые визуализации могут работать некорректно.")
        for error in errors:
            st.write(f"- {error}")
    
    # Тип визуализации
    st.subheader("2. Выбор визуализации")
    
    viz_type = st.selectbox(
        "Тип визуализации:",
        options=[
            "Распределение операций по часам",
            "Распределение операций по датам",
            "Heatmap: часы × даты",
            "Топ операций по количеству",
            "Сравнение дней",
            "Динамика операций (линейный график)",
            "Boxplot по часам"
        ],
        key="viz_type"
    )
    
    # Дополнительные настройки
    with st.expander("⚙️ Настройки визуализации"):
        use_log_scale = st.checkbox("Логарифмическая шкала", key="viz_log")
        show_trendline = st.checkbox("Показать трендовую линию", key="viz_trend")
        color_theme = st.selectbox(
            "Цветовая схема:",
            ["plotly", "viridis", "plasma", "inferno", "magma", "cividis"],
            key="viz_colors"
        )
    
    # Подготовка данных для визуализации
    st.subheader("3. График")
    
    # Создание агрегированных данных
    if 'DATE' in df.columns and 'HOUR' in df.columns and 'OPERATION_COUNT' in df.columns:
        try:
            # Создаем сводную таблицу для heatmap
            pivot_for_heatmap = pd.pivot_table(
                df,
                values='OPERATION_COUNT',
                index='HOUR',
                columns='DATE',
                aggfunc='sum',
                fill_value=0
            )
            
            # Агрегация по часам
            hourly_data = df.groupby('HOUR')['OPERATION_COUNT'].sum().reset_index()
            
            # Агрегация по датам
            daily_data = df.groupby('DATE')['OPERATION_COUNT'].sum().reset_index()
            
            # Топ операций
            if 'OPERATION_CODE' in df.columns:
                top_ops = df.groupby('OPERATION_CODE')['OPERATION_COUNT'].sum().reset_index()
                top_ops = top_ops.sort_values('OPERATION_COUNT', ascending=False).head(20)
            
        except Exception as e:
            st.error(f"Ошибка при подготовке данных: {e}")
            return
    else:
        st.error("Необходимы колонки: DATE, HOUR, OPERATION_COUNT")
        return
    
    # Отрисовка выбранного графика
    try:
        if viz_type == "Распределение операций по часам":
            fig = px.bar(
                hourly_data,
                x='HOUR',
                y='OPERATION_COUNT',
                title='Суммарное количество операций по часам',
                labels={'HOUR': 'Час', 'OPERATION_COUNT': 'Количество операций'},
                color='OPERATION_COUNT',
                color_continuous_scale=color_theme
            )
            fig.update_layout(xaxis=dict(tickmode='linear', dtick=1))
            if use_log_scale:
                fig.update_yaxes(type="log")
            st.plotly_chart(fig, use_container_width=True)
        
        elif viz_type == "Распределение операций по датам":
            fig = px.bar(
                daily_data,
                x='DATE',
                y='OPERATION_COUNT',
                title='Количество операций по датам',
                labels={'DATE': 'Дата', 'OPERATION_COUNT': 'Количество операций'},
                color='OPERATION_COUNT',
                color_continuous_scale=color_theme
            )
            if use_log_scale:
                fig.update_yaxes(type="log")
            st.plotly_chart(fig, use_container_width=True)
        
        elif viz_type == "Heatmap: часы × даты":
            fig = px.imshow(
                pivot_for_heatmap,
                title='Heatmap: распределение операций по часам и датам',
                labels=dict(x="Дата", y="Час", color="Операции"),
                aspect="auto",
                color_continuous_scale=color_theme
            )
            st.plotly_chart(fig, use_container_width=True)
        
        elif viz_type == "Топ операций по количеству":
            if 'OPERATION_CODE' in df.columns:
                fig = px.bar(
                    top_ops,
                    x='OPERATION_COUNT',
                    y='OPERATION_CODE',
                    orientation='h',
                    title='Топ-20 операций по количеству',
                    labels={'OPERATION_COUNT': 'Количество', 'OPERATION_CODE': 'Код операции'},
                    color='OPERATION_COUNT',
                    color_continuous_scale=color_theme
                )
                if use_log_scale:
                    fig.update_xaxes(type="log")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("В данных отсутствует колонка OPERATION_CODE")
        
        elif viz_type == "Сравнение дней":
            # Создаем subplot для нескольких дней
            top_days = daily_data.nlargest(5, 'OPERATION_COUNT')
            
            fig = make_subplots(
                rows=len(top_days),
                cols=1,
                subplot_titles=[f"Дата: {date.strftime('%Y-%m-%d')}" for date in top_days['DATE']],
                vertical_spacing=0.05
            )
            
            for idx, (_, row) in enumerate(top_days.iterrows(), 1):
                date_val = row['DATE']
                hour_values = df[df['DATE'] == date_val].groupby('HOUR')['OPERATION_COUNT'].sum()
                
                fig.add_trace(
                    go.Bar(
                        x=hour_values.index,
                        y=hour_values.values,
                        name=date_val.strftime('%Y-%m-%d'),
                        marker_color=px.colors.sequential.Viridis[idx % len(px.colors.sequential.Viridis)]
                    ),
                    row=idx,
                    col=1
                )
            
            fig.update_layout(
                title="Сравнение топ-5 дней по количеству операций",
                height=200 * len(top_days),
                showlegend=False
            )
            fig.update_xaxes(title_text="Час", row=len(top_days), col=1)
            fig.update_yaxes(title_text="Количество операций")
            
            st.plotly_chart(fig, use_container_width=True)
        
        elif viz_type == "Динамика операций (линейный график)":
            fig = px.line(
                daily_data.sort_values('DATE'),
                x='DATE',
                y='OPERATION_COUNT',
                title='Динамика операций по времени',
                markers=True,
                line_shape='linear'
            )
            if show_trendline:
                # Добавляем трендовую линию
                import numpy as np
                x_numeric = pd.to_numeric(daily_data['DATE'])
                y = daily_data['OPERATION_COUNT'].values
                coeffs = np.polyfit(x_numeric, y, 1)
                trendline = np.poly1d(coeffs)
                fig.add_scatter(
                    x=daily_data['DATE'].sort_values(),
                    y=trendline(x_numeric),
                    mode='lines',
                    name='Тренд',
                    line=dict(dash='dash', color='red')
                )
            st.plotly_chart(fig, use_container_width=True)
        
        elif viz_type == "Boxplot по часам":
            # Используем matplotlib/seaborn для boxplot
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Подготовка данных для boxplot
            hour_groups = []
            hours = sorted(df['HOUR'].unique())
            for hour in hours:
                hour_data = df[df['HOUR'] == hour]['OPERATION_COUNT']
                hour_groups.append(hour_data)
            
            ax.boxplot(hour_groups, labels=[str(h) for h in hours])
            ax.set_xlabel('Час')
            ax.set_ylabel('Количество операций')
            ax.set_title('Boxplot распределения операций по часам')
            ax.grid(True, alpha=0.3)
            
            if use_log_scale:
                ax.set_yscale('log')
            
            st.pyplot(fig)
            plt.close()
    
    except Exception as e:
        st.error(f"Ошибка при создании визуализации: {e}")
        st.exception(e)
    
    # Статистическая сводка
    st.subheader("4. Статистическая сводка")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**По часам:**")
        if 'hourly_data' in locals():
            st.write(f"- Среднее: {hourly_data['OPERATION_COUNT'].mean():.2f}")
            st.write(f"- Медиана: {hourly_data['OPERATION_COUNT'].median():.2f}")
            st.write(f"- Стандартное отклонение: {hourly_data['OPERATION_COUNT'].std():.2f}")
            st.write(f"- Минимум: {hourly_data['OPERATION_COUNT'].min():.2f}")
            st.write(f"- Максимум: {hourly_data['OPERATION_COUNT'].max():.2f}")
    
    with col2:
        st.markdown("**По датам:**")
        if 'daily_data' in locals():
            st.write(f"- Среднее: {daily_data['OPERATION_COUNT'].mean():.2f}")
            st.write(f"- Медиана: {daily_data['OPERATION_COUNT'].median():.2f}")
            st.write(f"- Стандартное отклонение: {daily_data['OPERATION_COUNT'].std():.2f}")
            st.write(f"- Минимум: {daily_data['OPERATION_COUNT'].min():.2f}")
            st.write(f"- Максимум: {daily_data['OPERATION_COUNT'].max():.2f}")


if __name__ == "__main__":
    main()
