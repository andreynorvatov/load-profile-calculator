import streamlit as st
# from help_system import render_help_button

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

info_page = st.Page(
    "pages/info.py",
    title="Инфо",
    icon=":material/info:",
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

# Кнопка справки
# render_help_button()

# # Кнопка сохранения агрегированных данных в CSV
# if "AGGREGATED_DATAFRAME" in st.session_state and st.session_state.AGGREGATED_DATAFRAME is not None:
#     st.sidebar.markdown("---")
#     st.sidebar.markdown("### 📤 Экспорт данных")
    
#     # Преобразуем aggregated_df в CSV с utf-8-sig для корректного отображения кириллицы в Excel
#     csv = st.session_state.AGGREGATED_DATAFRAME.to_csv(encoding='utf-8-sig')
    
#     st.sidebar.download_button(
#         label="💾 Сохранить как CSV",
#         data=csv,
#         file_name="aggregated_data_export.csv",
#         mime="text/csv",
#         key="download_csv_sidebar"
#     )
        
# Словарь с группами страниц
page_dict = {
    "Рассчет профиля НТ": load_testing_profile_calculation_group,
    "Другие": support_group
}

page = st.navigation(page_dict)
page.run()