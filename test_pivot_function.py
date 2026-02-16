#!/usr/bin/env python3
"""
Тестовый скрипт для демонстрации работы функции aggregate_by_hour_and_operation
"""

from src.csv_reader import read_csv
from src.remove_data import remove_weekends, remove_operation_codes
from src.aggregation import aggregate_by_hour_and_operation

def main():
    # Загружаем данные
    PATH_TO_CSV = "./data/test_data_2.csv"
    df = read_csv(PATH_TO_CSV, delimiter=";")
    
    print("Исходный DataFrame:")
    print(df.head())
    print(f"\nРазмер DataFrame: {df.shape}")
    print(f"\nКолонки: {df.columns.tolist()}")
    
    # Удаляем выходные
    df_weekdays = remove_weekends(df)
    
    # Удаляем ненужные коды операций (пример из main.py)
    codes_to_remove = ["/business-cards/удаление"]
    df_filtered = remove_operation_codes(df_weekdays, codes_to_remove)
    
    print(f"\nDataFrame после фильтрации:")
    print(df_filtered.head())
    print(f"Размер: {df_filtered.shape}")
    
    # Создаем сводную таблицу по HOUR и OPERATION_CODE
    print("\n" + "="*80)
    print("Сводная таблица: HOUR x OPERATION_CODE (сумма за все дни)")
    print("="*80)
    
    pivot = aggregate_by_hour_and_operation(df_filtered)
    
    print(f"\nРазмер сводной таблицы: {pivot.shape}")
    print(f"Часы в индексе: {len(pivot.index)} (должно быть 24)")
    print(f"Коды операций: {len(pivot.columns)}")
    print(f"\nПервые 10 часов:")
    print(pivot.head(10))
    
    print(f"\nВсе коды операций (всего {len(pivot.columns)}):")
    for i, code in enumerate(pivot.columns, 1):
        print(f"  {i:2d}. {code}")
    
    # Сохраняем в CSV для удобства
    output_path = "artifacts/pivot_hour_operation.csv"
    pivot.to_csv(output_path)
    print(f"\nСводная таблица сохранена в: {output_path}")

if __name__ == "__main__":
    main()
