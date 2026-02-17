import streamlit as st

# Вариант 1

# # Инициализация счетчика
# if 'COUNTER' not in st.session_state:
#     st.session_state.COUNTER = 0

# # Функция увеличения счетчика
# def increment_counter():
#     st.session_state.COUNTER += 1

# # Кнопка с callback
# st.button("Увеличить счетчик", on_click=increment_counter)


    

# Вариент 2

# Инициализация с помощью setdefault (самый быстрый способ)
st.session_state.setdefault('COUNTER', 0)

# Использование лямбды с update (минимальный код)
st.button("➕", on_click=lambda: st.session_state.update(COUNTER=st.session_state.COUNTER + 1))


st.write("### Текущее состояние:")
for key, value in st.session_state.items():
    st.write(f"{key}: {value}")
    st.divider()
    