import streamlit as st

from src.config import PAGE_ICON
from src.config import PAGE_LAYOUT
from src.config import PAGE_TITLE

# Инициализация страниц
data_upload_page = st.Page(
    "pages/data_upload.py",
    title="Загрузка данных",
    icon=":material/upload_file:",
)

choice_of_days_page = st.Page(
    "pages/choice_of_days.py",
    title="Выбор дней",
    icon=":material/select_check_box:",
)

peak_hour_definition_page = st.Page(
    "pages/peak_hour_definition.py",
    title="Определение пик-часа",
    icon=":material/stacked_line_chart:",
)

choice_of_operations_page = st.Page(
    "pages/choice_of_operations.py",
    title="Выбор операций",
    icon=":material/playlist_add_check:",
)

intensity_definition_page = st.Page(
    "pages/intensity_definition.py",
    title="Определение интенсивности",
    icon=":material/fact_check:",
)

info_page = st.Page(
    "pages/info.py",
    title="Инфо",
    icon=":material/info:",
)


# Настройка страницы
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=PAGE_LAYOUT,
    initial_sidebar_state="expanded",
)

st.logo(
    image=":material/bar_chart:",
)

# Добавление страниц к группам
load_testing_profile_calculation_group = [
    data_upload_page,
    choice_of_days_page,
    peak_hour_definition_page,
    choice_of_operations_page,
    intensity_definition_page,
]

support_group = [
    info_page,
]


# Кнопка очистки
if st.sidebar.button("Очистить данные", icon=":material/scan_delete:"):
    st.session_state.clear()
    st.rerun()  # Перезапуск для обновления интерфейса


# Словарь с группами страниц
page_dict = {
    "Расчет профиля НТ": load_testing_profile_calculation_group,
    "Другие": support_group,
}

page = st.navigation(page_dict)
page.run()
