import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Добавляем родительскую директорию в путь для импортов
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.aggregation import aggregate_by_hour_and_day


def main():
        
    # Проверяем наличие отфильтрованных данных
    if "FILTRED_DATAFRAME" not in st.session_state or st.session_state.FILTRED_DATAFRAME is None:
        st.warning("⚠️ Пожалуйста, загрузите данные на странице 'Загрузка данных'")
        return
    
    df = st.session_state.FILTRED_DATAFRAME
    
    # Инициализируем session state для хранения агрегированного датафрейма
    st.session_state.setdefault("AGGREGATED_DATAFRAME", None)    
   
    # Выполняем агрегацию
    try:
        with st.spinner("Выполняется агрегация данных..."):
            aggregated_df = aggregate_by_hour_and_day(df)
        
        # Преобразуем названия колонок-дат в формат ДД.ММ.ГГГГ
        new_columns = {}
        for col in aggregated_df.columns:
            if isinstance(col, pd.Timestamp):
                new_columns[col] = col.strftime("%d.%m.%Y")
            else:
                new_columns[col] = col
        aggregated_df = aggregated_df.rename(columns=new_columns)
        
        # Сохраняем агрегированный датафрейм в session_state
        st.session_state.AGGREGATED_DATAFRAME = aggregated_df
        
        st.subheader("Агрегированные данные")
        st.markdown("""
        Таблица показывает распределение операций по часам (0-23) и дням.
        - **Строки**: часы суток
        - **Колонки**: даты
        - **Дополнительные колонки**:
            - `Ср.знач` - среднее значение по всем дням для каждого часа
            - `90%` - 90-й перцентиль по всем дням для каждого часа
        """)
        
        # Отображаем агрегированный датафрейм (24 строки - часы 0-23)
        st.dataframe(
            aggregated_df,
            use_container_width=True,
            height=900  # Фиксируем высоту для отображения всех 24 строк
        )
        
        # Показываем дополнительную статистику
        st.markdown("---")
        st.subheader("Статистика по часам")
        
        col1, col2 = st.columns(2)
        with col1:
            total_operations = aggregated_df.drop(columns=["Ср.знач", "90%"]).sum().sum()
            st.metric("Общее количество операций", f"{total_operations:,.0f}")
        
        with col2:
            avg_daily_total = aggregated_df.drop(columns=["Ср.знач", "90%"]).sum().mean()
            st.metric("Среднее количество операций в день", f"{avg_daily_total:,.0f}")
        
        # Возможность скачивания агрегированных данных
        st.download_button(
            label="📥 Скачать агрегированные данные (CSV)",
            data=aggregated_df.to_csv().encode("utf-8"),
            file_name="aggregated_data.csv",
            mime="text/csv",
            key="download_aggregated"
        )
        
    except ValueError as e:
        st.error(f"❌ Ошибка: {e}")
    except KeyError as e:
        st.error(f"❌ Ошибка: Отсутствуют необходимые колонки в данных. {e}")
    except TypeError as e:
        st.error(f"❌ Ошибка: Неверный тип данных. {e}")
    except Exception as e:
        st.error(f"❌ Неизвестная ошибка при агрегации: {e}")


if __name__ == "__main__":
    main()
