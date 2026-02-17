#!/usr/bin/env python3
"""
Тестовая проверка оптимизированного csv_reader
"""

import sys
from pathlib import Path

# Добавляем путь к streamlit_app
sys.path.insert(0, str(Path(__file__).resolve().parent / 'streamlit_app' / 'src'))

from csv_reader import read_uploaded_file

# Тестируем на примере данных
test_file = Path(__file__).resolve().parent / 'data' / 'example.csv'

print(f"Тестирование файла: {test_file}")
print("=" * 60)

with open(test_file, 'rb') as f:
    df, filename = read_uploaded_file(f)
    
    print(f"Файл загружен: {filename}")
    print(f"Размер DataFrame: {df.shape}")
    print(f"Колонки: {list(df.columns)}")
    print()
    print("Типы данных:")
    for col, dtype in df.dtypes.items():
        print(f"  {col}: {dtype}")
    print()
    print("Память:")
    memory_usage = df.memory_usage(deep=True)
    for col, mem in memory_usage.items():
        print(f"  {col}: {mem:,} bytes")
    print(f"  Общая память: {memory_usage.sum():,} bytes")
    print()
    print("Первые 5 строк:")
    print(df.head())
    print()
    print("Пример значений DATE:")
    print(df['DATE'].head())
    print()
    print("Проверка на NaT в DATE:", df['DATE'].isna().sum())
    print()
    print("Уникальные значения HOUR:", sorted(df['HOUR'].unique()))
    print()
    print("Уникальные значения OPERATION_CODE (первые 5):")
    print(df['OPERATION_CODE'].unique()[:5])

print()
print("✅ Тест завершен успешно!")
