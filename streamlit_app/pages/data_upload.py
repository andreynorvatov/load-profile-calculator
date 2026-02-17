import streamlit as st
import pandas as pd
from src.csv_reader import read_csv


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
            # Используем кэширование для загрузки данных
            st.session_state.ROW_DATAFRAME = pd.read_csv(uploaded_file, decimal=',')
            st.session_state.ROW_DATA_FILENAME = uploaded_file.name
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
    
    # Отображение данных, если они есть
    if st.session_state.ROW_DATAFRAME is not None:
        st.success(f"✅ Загружен файл: **{st.session_state.ROW_DATA_FILENAME}**")

        tab1, tab2 = st.tabs(["Данные", "Мета"])
        
        with tab1:          
            st.dataframe(st.session_state.ROW_DATAFRAME, width="stretch", hide_index=True)
            
        with tab2:
            # Добавляем информацию о размере данных
            st.caption(f"Строк: {len(st.session_state.ROW_DATAFRAME):,}, Колонок: {len(st.session_state.ROW_DATAFRAME.columns)}")
    else:
        st.info("👆 Пожалуйста, загрузите данные или используйте тестовые.")

   
    # # Проверяем, есть ли уже данные в session state
    # if st.session_state.ROW_DATAFRAME is not None:
        
    #     st.success(f"✅ Загружен файл {st.session_state.ROW_DATA_FILENAME}")
    #     st.dataframe(st.session_state.ROW_DATAFRAME, width="stretch")
        
    # else:
    #     # Загружаем новые данные только если в session state пусто
    #     if uploaded_file is not None:
    #         try:
    #             st.session_state.ROW_DATAFRAME = pd.read_csv(uploaded_file, decimal=',')
    #             st.session_state.ROW_DATA_FILENAME = uploaded_file.name

    #         except Exception as e:
    #             st.error(f"Ошибка при чтении файла: {e}")
    #             return
    #     elif use_sample:
    #         # TODO Сделать генерацию фейковых данных
    #         # sample_path = get_sample_data_path()
    #         # df = load_data(sample_path)
    #         # data_source = f"Тестовые данные: {sample_path}"
    #         st.warning("Todo Сделать генерацию фейковых данных")
            
    
    # if st.session_state.ROW_DATAFRAME is None:
    #     st.info("Пожалуйста, загрузите данные или используйте тестовые.")
    #     return
    


if __name__ == "__main__":
    main()
