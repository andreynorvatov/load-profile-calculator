import streamlit as st

import pandas as pd
import numpy as np

# Создаем пример данных
data = pd.DataFrame({
    'Продукт': ['A', 'B', 'C', 'D', 'E'],
    'Продажи': [12500, 8700, 15200, 6300, 19800],
    'Изменение %': [0.15, -0.08, 0.22, -0.12, 0.31],
    'Рейтинг': [4.5, 3.8, 4.9, 3.2, 5.0]
})

def create_data_bars(series, max_value=None):
    """Создает HTML с псевдо-гистограммами"""
    if max_value is None:
        max_value = series.max()
    
    bars = []
    for val in series:
        width = int((val / max_value) * 100)
        # Компактный HTML без лишних пробелов и переносов строк
        bar = ('<div style="display: flex; align-items: center;">'
               '<div style="width: 50px; text-align: right;">{value:,.0f}</div>'
               '<div style="flex-grow: 1; margin-left: 10px;">'
               '<div style="background-color: #4CAF50; width: {width}%; height: 20px; border-radius: 3px;"></div>'
               '</div></div>').format(value=val, width=width)
        bars.append(bar)
    return bars

# Создаем копию данных с HTML
viz_data = data.copy()
viz_data['Гистограмма'] = create_data_bars(data['Продажи'])

# Отображаем с поддержкой HTML
st.write(viz_data.to_html(escape=False), unsafe_allow_html=True)

# Вариант 1

# # Инициализация счетчика
# if 'COUNTER' not in st.session_state:
#     st.session_state.COUNTER = 0

# # Функция увеличения счетчика
# def increment_counter():
#     st.session_state.COUNTER += 1

# # Кнопка с callback
# st.button("Увеличить счетчик", on_click=increment_counter)


# Вариант 2


# Инициализация с помощью setdefault (самый быстрый способ)
st.session_state.setdefault('COUNTER', 0)

# Использование лямбды с update (минимальный код)
st.button("➕", on_click=lambda: st.session_state.update(COUNTER=st.session_state.COUNTER + 1))

st.write("### Текущее состояние:")
for key, value in st.session_state.items():
    st.write(f"{key}: {value}")
    st.divider()
