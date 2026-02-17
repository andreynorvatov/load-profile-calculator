import streamlit as st

# Добавляем корневую директорию проекта в path
from pathlib import Path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Инициализация страниц
data_upload_page = st.Page(
    "pages/data_upload.py",
    title="Загрузка данных",
    icon=":material/swap_horiz:",
)

choice_of_days_page = st.Page(
    "pages/choice_of_days.py",
    title="Выбор дней",
    icon=":material/swap_horiz:",
)

peak_hour_definition_page = st.Page(
    "pages/peak_hour_definition.py",
    title="Определение пик-часа",
    icon=":material/sprint:",
)

info_page = st.Page(
    "pages/info.py",
    title="Инфо",
    icon=":material/sprint:",
)


# Настройка страницы
st.set_page_config(
    page_title="Расчет профиля НТ",
    page_icon=":material/calculate:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Добавление страниц к группам
load_testing_profile_calculation_group = [
    data_upload_page,
    choice_of_days_page,
    peak_hour_definition_page
]

support_group = [
    info_page,
]

# Кнопка "Очистить данные" в сайдбаре
# if 'df' in st.session_state and st.session_state.df is not None:
#     if st.sidebar.button("Очистить данные", icon=":material/scan_delete:", type="secondary", key="clear_data_sidebar"):
#         st.session_state.df = None
#         st.session_state.data_source = ""
#         st.rerun()

# Кнопка очистки
if st.sidebar.button("Очистить данные", icon=":material/scan_delete:"):
    st.session_state.clear()
    st.rerun()  # Перезапуск для обновления интерфейса
        
# Словарь с группами страниц
page_dict = {
    "Рассчет профиля НТ": load_testing_profile_calculation_group,
    "Другие": support_group
}

page = st.navigation(page_dict)
page.run()