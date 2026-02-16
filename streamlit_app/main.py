"""
Главный файл Streamlit приложения с навигацией по страницам.
"""

import streamlit as st
from pathlib import Path
import sys

# Добавляем корневую директорию проекта в path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Настройка страницы
st.set_page_config(
    page_title="Profile Calc - Анализ данных",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Импорт страниц
from streamlit_app.pages.overview import main as overview_main
from streamlit_app.pages.aggregation import main as aggregation_main
from streamlit_app.pages.visualization import main as visualization_main
from streamlit_app.pages.detailed import main as detailed_main

# Создание навигации
pages = {
    "📊 Обзор данных": overview_main,
    "🔢 Агрегация": aggregation_main,
    "📈 Визуализация": visualization_main,
    "📋 Детальный анализ": detailed_main,
}

# Заголовок приложения
st.title("📊 Profile Calc - Анализ данных операций")
st.markdown("---")

# Создание навигации через sidebar
st.sidebar.title("Навигация")
selected_page = st.sidebar.radio(
    "Выберите страницу:",
    options=list(pages.keys()),
    key="page_selector"
)

# Информация о данных в sidebar
st.sidebar.markdown("---")
st.sidebar.info("""
**Загрузка данных**  
Данные загружаются автоматически из файла `data/test_data.csv`.  
Для использования своих данных измените путь в `utils.py`.
""")

# Отображение выбранной страницы
if selected_page:
    pages[selected_page]()
