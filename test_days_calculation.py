#!/usr/bin/env python3
"""Тест для проверки расчета количества дней"""

import pandas as pd
from io import StringIO

# Тестовые данные из задания
csv_data = """OPERATION_CODE,OPERATION_COUNT,DATE,HOUR
/business-cards/1,1,11.02.2026,1
/business-cards/2,2,12.02.2026,19
/business-cards/3,3,13.02.2026,20
/business-cards/3,4,14.02.2026,21
/business-cards/4,5,15.02.2026,10
/business-cards/5,6,12.02.2026,19"""

# Читаем данные
df = pd.read_csv(
    StringIO(csv_data),
    decimal=',',
    dtype={'OPERATION_CODE': 'string', 'OPERATION_COUNT': 'float32', 'HOUR': 'int8'}
)
df['DATE'] = pd.to_datetime(df['DATE'], format='%d.%m.%Y', dayfirst=True)

# Вычисляем как в исправленном коде
min_date = df['DATE'].min()
max_date = df['DATE'].max()
days_difference = (max_date - min_date).days + 1  # Исправленная формула

print(f"Минимальная дата: {min_date}")
print(f"Максимальная дата: {max_date}")
print(f"Количество дней (исправленное): {days_difference}")
print(f"Уникальных дат в данных: {df['DATE'].dt.date.nunique()}")

# Проверка
expected_days = 5
if days_difference == expected_days:
    print(f"✓ Тест пройден: {days_difference} == {expected_days}")
else:
    print(f"✗ Тест провален: {days_difference} != {expected_days}")
