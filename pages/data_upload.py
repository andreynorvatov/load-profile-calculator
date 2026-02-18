"""
Страница загрузки и фильтрации данных.
"""

import pandas as pd
import streamlit as st

from src.core.filtering import remove_days
from src.core.filtering import remove_operation_codes
from src.core.filtering import remove_weekends
from src.core.reader import read_uploaded_file


def main():
    # ========== Инициализация session state для хранения данных ==========
    st.session_state.setdefault("ROW_DATAFRAME", None)  # Оригинальные данные (до фильтрации)
    st.session_state.setdefault("ROW_DATA_FILENAME", "")
    st.session_state.setdefault("FILTERED_DATAFRAME", None)  # Данные после применения фильтров (текущие)
    st.session_state.setdefault("REMOVE_WEEKENDS_ENABLED", False)
    st.session_state.setdefault("REMOVED_OPERATION_CODES", [])
    st.session_state.setdefault("REMOVED_DAYS", [])

    # ========== ЗАГРУЗКА ДАННЫХ (в основной области) ==========
    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Загрузите CSV файл с данными",
            type=["csv"],
            key="agg_uploader",
        )

    with col2:
        st.markdown("**Или используйте тестовые данные:**")
        use_sample = st.button("Загрузить тестовые данные", type="secondary", key="agg_sample")

    # Обработка загрузки файла (только при смене файла)
    if uploaded_file is not None:
        # Проверяем, загружен ли новый файл (сравниваем с ROW_DATA_FILENAME)
        if uploaded_file.name != st.session_state.ROW_DATA_FILENAME:
            try:
                # Загружаем данные в ROW_DATAFRAME (оригинальные)
                (
                    st.session_state.ROW_DATAFRAME,
                    st.session_state.ROW_DATA_FILENAME,
                ) = read_uploaded_file(uploaded_file)
                # Копируем в FILTERED_DATAFRAME (текущие, пока без фильтров)
                st.session_state.FILTERED_DATAFRAME = (
                    st.session_state.ROW_DATAFRAME.copy()
                )
                # Сбрасываем фильтры
                st.session_state.REMOVE_WEEKENDS_ENABLED = False
                st.session_state.REMOVED_OPERATION_CODES = []
                st.session_state.REMOVED_DAYS = []
            except Exception as e:
                st.error(f"Ошибка при загрузке данных: {e}")
                return

    elif use_sample and st.session_state.ROW_DATAFRAME is None:
        # Если нет загруженного файла и нажата кнопка тестовых данных
        with st.spinner("Генерация тестовых данных..."):
            st.warning("Todo Сделать генерацию фейковых данных")
            st.session_state.ROW_DATA_FILENAME = "Тестовые данные"
        # Копируем загруженные данные в FILTERED_DATAFRAME (текущие)
        st.session_state.FILTERED_DATAFRAME = st.session_state.ROW_DATAFRAME.copy()
        # Сбрасываем фильтры
        st.session_state.REMOVE_WEEKENDS_ENABLED = False
        st.session_state.REMOVED_OPERATION_CODES = []
        st.session_state.REMOVED_DAYS = []

    # ========== SIDEBAR С ФИЛЬТРАМИ (только если данные загружены) ==========
    if st.session_state.ROW_DATAFRAME is not None:
        st.sidebar.subheader(":material/instant_mix: Фильтрация данных")

        # Чекбокс для удаления выходных дней
        remove_weekends_checkbox = st.sidebar.checkbox(
            "Удалить выходные дни",
            value=st.session_state.REMOVE_WEEKENDS_ENABLED,
            key="remove_weekends_cb",
        )

        # Мультиселект для удаления OPERATION_CODE
        operation_codes_multiselect = None
        # Определяем полный набор кодов из ROW_DATAFRAME (оригинальные данные)
        base_df_for_options = st.session_state.ROW_DATAFRAME
        if (
            base_df_for_options is not None
            and "OPERATION_CODE" in base_df_for_options.columns
        ):
            unique_operation_codes = sorted(
                base_df_for_options["OPERATION_CODE"].dropna().unique().tolist()
            )

            # Очищаем состояние виджета от невалидных значений
            widget_key = "operation_codes_multiselect"
            if widget_key in st.session_state:
                current_widget_val = st.session_state[widget_key]
                if isinstance(current_widget_val, list):
                    valid_val = [
                        v
                        for v in current_widget_val
                        if v in unique_operation_codes
                    ]
                    if valid_val != current_widget_val:
                        st.session_state[widget_key] = valid_val

            # Фильтруем REMOVED_OPERATION_CODES
            valid_default_codes = [
                code
                for code in st.session_state.REMOVED_OPERATION_CODES
                if code in unique_operation_codes
            ]
            operation_codes_multiselect = st.sidebar.multiselect(
                "Удалить коды операций",
                options=unique_operation_codes,
                default=valid_default_codes,
                key=widget_key,
            )

        # Мультиселект для удаления дней (дат)
        days_multiselect = None
        if base_df_for_options is not None and "DATE" in base_df_for_options.columns:
            # Получаем уникальные даты из ROW_DATAFRAME
            unique_dates_series = (
                base_df_for_options["DATE"].dropna().dt.date.unique()
            )
            unique_dates = sorted(
                [d.strftime("%Y-%m-%d") for d in unique_dates_series]
            )

            # Очищаем состояние виджета от невалидных значений
            widget_key_days = "days_multiselect"
            if widget_key_days in st.session_state:
                current_widget_val = st.session_state[widget_key_days]
                if isinstance(current_widget_val, list):
                    valid_val = [
                        v for v in current_widget_val if v in unique_dates
                    ]
                    if valid_val != current_widget_val:
                        st.session_state[widget_key_days] = valid_val

            # Фильтруем REMOVED_DAYS
            valid_default_days = [
                d for d in st.session_state.REMOVED_DAYS if d in unique_dates
            ]
            days_multiselect = st.sidebar.multiselect(
                "Удалить дни",
                options=unique_dates,
                default=valid_default_days,
                key=widget_key_days,
            )

        # Функция для применения всех активных фильтров
        def apply_filters(df):
            result = df.copy()
            if st.session_state.REMOVE_WEEKENDS_ENABLED:
                result = remove_weekends(result)
            if st.session_state.REMOVED_OPERATION_CODES:
                result = remove_operation_codes(
                    result, st.session_state.REMOVED_OPERATION_CODES
                )
            if st.session_state.REMOVED_DAYS:
                result = remove_days(result, st.session_state.REMOVED_DAYS)
            return result

        # Обработка изменений фильтров
        filters_changed = False

        if (
            remove_weekends_checkbox
            != st.session_state.REMOVE_WEEKENDS_ENABLED
        ):
            st.session_state.REMOVE_WEEKENDS_ENABLED = remove_weekends_checkbox
            filters_changed = True

        if (
            operation_codes_multiselect is not None
            and operation_codes_multiselect
            != st.session_state.REMOVED_OPERATION_CODES
        ):
            st.session_state.REMOVED_OPERATION_CODES = operation_codes_multiselect
            filters_changed = True

        if (
            days_multiselect is not None
            and days_multiselect != st.session_state.REMOVED_DAYS
        ):
            st.session_state.REMOVED_DAYS = days_multiselect
            filters_changed = True

        if filters_changed and st.session_state.ROW_DATAFRAME is not None:
            try:
                # Применяем фильтры к оригинальным данным и сохраняем результат
                st.session_state.FILTERED_DATAFRAME = apply_filters(
                    st.session_state.ROW_DATAFRAME
                )
                st.rerun()
            except Exception as e:
                st.error(f"Ошибка при применении фильтров: {e}")
                # Сбрасываем изменения
                if (
                    remove_weekends_checkbox
                    != st.session_state.REMOVE_WEEKENDS_ENABLED
                ):
                    st.session_state.REMOVE_WEEKENDS_ENABLED = (
                        not remove_weekends_checkbox
                    )
                if (
                    operation_codes_multiselect is not None
                    and operation_codes_multiselect
                    != st.session_state.REMOVED_OPERATION_CODES
                ):
                    st.session_state.REMOVED_OPERATION_CODES = []
                if (
                    days_multiselect is not None
                    and days_multiselect != st.session_state.REMOVED_DAYS
                ):
                    st.session_state.REMOVED_DAYS = []

    # ========== ОТОБРАЖЕНИЕ ДАННЫХ ==========
    if st.session_state.FILTERED_DATAFRAME is not None:
        # Извлечение минимальной и максимальной даты из текущих (отфильтрованных) данных
        min_date = st.session_state.FILTERED_DATAFRAME["DATE"].min()
        max_date = st.session_state.FILTERED_DATAFRAME["DATE"].max()
        days_difference = (
            (max_date - min_date).days + 1
            if pd.notna(min_date) and pd.notna(max_date)
            else 0
        )

        unique_ops = st.session_state.FILTERED_DATAFRAME[
            "OPERATION_CODE"
        ].nunique()
        min_date_str = (
            min_date.strftime("%d.%m.%Y") if pd.notna(min_date) else "N/A"
        )
        max_date_str = (
            max_date.strftime("%d.%m.%Y") if pd.notna(max_date) else "N/A"
        )
        st.caption(
            f"Строк: {len(st.session_state.FILTERED_DATAFRAME):,}, "
            f"Уникальных кодов операций: {unique_ops}, "
            f"Диапазон дат: {min_date_str}-{max_date_str}, "
            f"Дней: {days_difference}"
        )

        # Отображение основных данных (текущих, после фильтрации)
        st.dataframe(
            st.session_state.FILTERED_DATAFRAME,
            width="stretch",
            hide_index=True,
            column_config={
                "DATE": st.column_config.DateColumn(format="DD.MM.YYYY")
            },
        )

    else:
        st.info("Загрузите данные или используйте тестовые.")


if __name__ == "__main__":
    main()
