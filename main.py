from src.csv_reader import read_csv
from src.remove_data import remove_weekends, remove_operation_codes
from src.aggregation import aggregate_by_hour_and_day, calculate_daily_statistics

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
    

if __name__ == "__main__":
    main()


    # def get_operation_summary(
    #         df: pd.DataFrame,
    #         group_by: Optional[list] = None
    # ) -> pd.DataFrame:
    #     """
    #     Создает сводную таблицу по операциям.
    #
    #     Args:
    #         df: DataFrame с данными операций
    #         group_by: Колонки для группировки. По умолчанию ['CLIENT_ID', 'DATE', 'HOUR']
    #
    #     Returns:
    #         Сгруппированный DataFrame с агрегированными значениями
    #     """
    #     if group_by is None:
    #         group_by = ['CLIENT_ID', 'DATE', 'HOUR']
    #
    #     # Проверяем наличие колонок для группировки
    #     available_columns = [col for col in group_by if col in df.columns]
    #
    #     if not available_columns:
    #         raise ValueError(f"None of the group_by columns exist in DataFrame: {group_by}")
    #
    #     # Группируем и суммируем
    #     summary = (
    #         df.groupby(available_columns)['OPERATION_COUNT']
    #         .sum()
    #         .reset_index()
    #         .sort_values(available_columns)
    #     )
    #
    #     return summary
    #
    #
    # def filter_by_operation_code(
    #         df: pd.DataFrame,
    #         operation_pattern: str
    # ) -> pd.DataFrame:
    #     """
    #     Фильтрует DataFrame по паттерну в OPERATION_CODE.
    #
    #     Args:
    #         df: DataFrame с данными
    #         operation_pattern: Паттерн для фильтрации (поддерживается regex)
    #
    #     Returns:
    #         Отфильтрованный DataFrame
    #     """
    #     mask = df['OPERATION_CODE'].str.contains(operation_pattern, na=False, regex=True)
    #     return df[mask].copy()
    #
    #
    # def load_and_prepare(
    #         filepath: Union[str, Path],
    #         **kwargs
    # ) -> pd.DataFrame:
    #     """
    #     Удобная функция для загрузки и подготовки данных.
    #
    #     Args:
    #         filepath: Путь к CSV файлу
    #         **kwargs: Дополнительные параметры для read_csv()
    #
    #     Returns:
    #         Подготовленный pandas DataFrame
    #
    #     Example:
    #         >>> df = load_and_prepare('data/example.csv')
    #         >>> print(df.head())
    #     """
    #     return read_csv(filepath, **kwargs)

# Обнови aggregate_by_hour_and_day, что бы процентно распределение вычислялось вот так

# Ср.знач за все дни,	Процентное соотношение часа к макс.часу
# 4	3%
# 0	0%
# 0	0%
# 0	0%
# 2	1%
# 5	3%
# 3	2%
# 7	5%
# 17	11%
# 10	6%
# 53	34%
# 71	46%
# 83	54%
# 98	64%
# 139	90%
# 123	80%
# 154	100%
# 129	84%
# 78	51%
# 34	22%
# 14	9%
# 2	1%
# 3	2%
# 5	3%