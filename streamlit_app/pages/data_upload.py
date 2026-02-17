import streamlit as st
import sys
from pathlib import Path

# Добавляем родительскую директорию в путь для импортов
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.csv_reader import read_uploaded_file


def main():
    # Инициализация session state для хранения данных
    st.session_state.setdefault("ROW_DATAFRAME", None)
    st.session_state.setdefault("ROW_DATA_FILENAME", "")

    # Загрузка данных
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

    # Обработка загрузки файла или тестовых данных
    if uploaded_file is not None:
        try:
            st.session_state.ROW_DATAFRAME, st.session_state.ROW_DATA_FILENAME = read_uploaded_file(
                uploaded_file
            )
        except Exception as e:
            st.error(f"Ошибка при чтении файла: {e}")
            return

    elif use_sample:
        # Если нет загруженного файла и нажата кнопка тестовых данных
        if st.session_state.ROW_DATAFRAME is None:
            with st.spinner("Генерация тестовых данных..."):
                # st.session_state.ROW_DATAFRAME = generate_sample_data()
                st.warning("Todo Сделать генерацию фейковых данных")
                st.session_state.ROW_DATA_FILENAME = "Тестовые данные"

    # Отображение справочных данных
    if st.session_state.ROW_DATAFRAME is not None:
        # Извлечение минимальной и максимальной даты
        min_date = st.session_state.ROW_DATAFRAME['DATE'].min()
        max_date = st.session_state.ROW_DATAFRAME['DATE'].max()
        days_difference = (max_date - min_date).days

        st.caption(
            f"Строк: {len(st.session_state.ROW_DATAFRAME):,}, Колонок: {len(st.session_state.ROW_DATAFRAME.columns)}, Диапазон дат: {min_date}-{max_date}, Дней: {days_difference}")

        # Отображение основных данных
        st.dataframe(st.session_state.ROW_DATAFRAME, width="stretch", hide_index=True)


    else:
        st.info("👆 Пожалуйста, загрузите данные или используйте тестовые.")


if __name__ == "__main__":
    main()
