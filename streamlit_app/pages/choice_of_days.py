import streamlit as st
import pandas as pd
import numpy as np


def advanced_filtering():
    st.title("Продвинутая фильтрация DataFrame")

    # Создаем тестовые данные
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    df = pd.DataFrame({
        'Дата': dates,
        'Продажи': np.random.randint(100, 1000, 100),
        'Регион': np.random.choice(['Север', 'Юг', 'Запад', 'Восток'], 100),
        'Менеджер': np.random.choice(['Иванов', 'Петров', 'Сидоров', 'Кузнецов'], 100),
        'Статус': np.random.choice(['Завершен', 'В процессе', 'Отменен'], 100)
    })

    # Создаем боковую панель с фильтрами
    with st.sidebar:
        st.header("Фильтры исключения")

        # Фильтр по регионам
        exclude_regions = st.multiselect(
            "Исключить регионы:",
            options=df['Регион'].unique()
        )

        # Фильтр по менеджерам
        exclude_managers = st.multiselect(
            "Исключить менеджеров:",
            options=df['Менеджер'].unique()
        )

        # Фильтр по статусам
        exclude_statuses = st.multiselect(
            "Исключить статусы:",
            options=df['Статус'].unique()
        )

        # Фильтр по диапазону продаж
        st.subheader("Диапазон продаж")
        min_sales, max_sales = st.slider(
            "Исключить продажи вне диапазона:",
            min_value=int(df['Продажи'].min()),
            max_value=int(df['Продажи'].max()),
            value=(int(df['Продажи'].min()), int(df['Продажи'].max()))
        )

        # Кнопка применения фильтров
        apply_filters = st.button("Применить фильтры")
        reset_filters = st.button("Сбросить фильтры")

    # Применяем фильтры
    filtered_df = df.copy()

    if apply_filters or 'filters_applied' in st.session_state:
        if exclude_regions:
            filtered_df = filtered_df[~filtered_df['Регион'].isin(exclude_regions)]

        if exclude_managers:
            filtered_df = filtered_df[~filtered_df['Менеджер'].isin(exclude_managers)]

        if exclude_statuses:
            filtered_df = filtered_df[~filtered_df['Статус'].isin(exclude_statuses)]

        filtered_df = filtered_df[
            (filtered_df['Продажи'] >= min_sales) &
            (filtered_df['Продажи'] <= max_sales)
            ]

        st.session_state.filters_applied = True

    if reset_filters:
        st.session_state.filters_applied = False
        st.experimental_rerun()

    # Отображаем исходные и отфильтрованные данные
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Исходные данные")
        st.dataframe(df.head(10), use_container_width=True)
        st.caption(f"Всего записей: {len(df)}")

    with col2:
        st.subheader("После фильтрации")
        st.dataframe(filtered_df.head(10), use_container_width=True)
        st.caption(f"Записей после фильтрации: {len(filtered_df)}")

    # Статистика по фильтрации
    if len(filtered_df) < len(df):
        st.success(f"Исключено {len(df) - len(filtered_df)} записей")


if __name__ == "__main__":
    advanced_filtering()