import streamlit as st

# Добавляем корневую директорию проекта в path
from pathlib import Path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Инициализация страниц
load_testing_profile_calculation_page = st.Page(
    "pages/load_testing_profile_calculation.py",
    title="Расчет профиля",
    icon=":material/swap_horiz:",
)

info_page = st.Page(
    "pages/info.py",
    title="Инфо",
    icon=":material/sprint:",
)

page = st.navigation([
    load_testing_profile_calculation_page,
    info_page
]
)

# Настройка страницы
st.set_page_config(
    page_title="Расчет профиля НТ",
    page_icon=":material/calculate:",
    layout="wide",
    initial_sidebar_state="expanded"
)

page.run()