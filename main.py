from src_cli.csv_reader import read_csv
from src_cli.remove_data import remove_weekends, remove_operation_codes
from src_cli.aggregation import aggregate_by_hour_and_day, calculate_daily_statistics, get_mean_and_p90, find_hours_by_stats, get_hourly_values_for_stats, aggregate_by_hour_and_operation

import pandas as pd

from src_cli.visualization import plot_operations
from src_cli.visualization_interactive import plot_operations_interactive, plot_single_day_comparison_interactive
def main():
    # PATH_TO_CSV = "./data/test_data.csv"
    PATH_TO_CSV = "./data/test_data_2.csv"

    df = read_csv(PATH_TO_CSV, delimiter=";")

    print("Исходный DataFrame:")
    print(df)

    print("\nТипы данных:")
    print(df.dtypes)

    df_weekdays = remove_weekends(df)

    print("\nDataFrame после удаления выходных:")
    print(df_weekdays)

    # Пример удаления строк по списку OPERATION_CODE
    codes_to_remove = ["/business-cards/удаление",]

    df_filtered = remove_operation_codes(df_weekdays, codes_to_remove)
    print("\nDataFrame после удаления OPERATION_CODE:", codes_to_remove)
    print(df_filtered)
    
    df_aggregate_by_hour_and_day = aggregate_by_hour_and_day(df_filtered)
    print("\nDataFrame агрегированный по дат и времени")
    print(df_aggregate_by_hour_and_day)
    
    df_calculate_daily_statistics = calculate_daily_statistics(df_aggregate_by_hour_and_day)
    print("\nDataFrame Интенсивность в пик-час каждого дня")
    print(df_calculate_daily_statistics)
    
    stats = get_mean_and_p90(df_calculate_daily_statistics)
    print("\nИзвлеченные статистики:")
    print(f"Среднее (Ср.знач): {stats['mean']}")
    print(f"90-й перцентиль (90%): {stats['p90']}")
    
    hours = find_hours_by_stats(df_aggregate_by_hour_and_day, stats)
    print("\nЧасы, соответствующие статистикам:")
    print(f"Час для среднего значения (mean_hour): {hours['mean_hour']}")
    print(f"Час для 90-го перцентиля (p90_hour): {hours['p90_hour']}")
    
    # Получаем значения по дням для найденных часов
    hourly_values = get_hourly_values_for_stats(df_aggregate_by_hour_and_day, hours)
    print("\nЗначения по дням для mean_hour и p90_hour:")
    for hour_type, day_values in hourly_values.items():
        if day_values is None:
            print(f"{hour_type}: не найден")
        else:
            print(f"{hour_type}:")
            for date, value in day_values.items():
                print(f"  {date.date()}: {value}")
    

    # Статический график (matplotlib/seaborn)
    plot_operations(df_aggregate_by_hour_and_day)

    # Интерактивный комплексный график (Plotly)
    fig_interactive = plot_operations_interactive(
        df_aggregate_by_hour_and_day,
        save_path="artifacts/interactive_operations.html"
    )
    print("\nИнтерактивный график сохранен в: artifacts/interactive_operations.html")
    print("Откройте этот файл в браузере для просмотра.")

    # Интерактивный график для одного конкретного дня
    # Берем первый день из данных
    date_columns = [col for col in df_aggregate_by_hour_and_day.columns if isinstance(col, pd.Timestamp)]
    if date_columns:
        first_day = date_columns[0]
        fig_single = plot_single_day_comparison_interactive(
            df_aggregate_by_hour_and_day,
            day=first_day,
            save_path=f"artifacts/interactive_single_day_{first_day.strftime('%Y%m%d')}.html"
        )
        print(f"Интерактивный график за {first_day.strftime('%d.%m.%Y')} сохранен в: artifacts/interactive_single_day_{first_day.strftime('%Y%m%d')}.html")

    pivot = aggregate_by_hour_and_operation(df_filtered, aggregation="p90")
    print(pivot)
    
if __name__ == "__main__":
    main()

