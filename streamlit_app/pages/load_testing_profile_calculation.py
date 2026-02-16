import streamlit as st
import pandas as pd
from src.csv_reader import read_csv

st.text("Main page")

def main():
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
        # TODO Сделать генерацию фейковых данных
        # sample_path = get_sample_data_path()
        # df = load_data(sample_path)
        # data_source = f"Тестовые данные: {sample_path}"
        st.warning("Todo Сделать генерацию фейковых данных")
        data_source = None
        
    if df is None:
        st.info("Пожалуйста, загрузите данные или используйте тестовые.")
        return
    
    st.success(f"✅ {data_source}")
    
    st.dataframe(df, width="stretch")
    
if __name__ == "__main__":
    main()
