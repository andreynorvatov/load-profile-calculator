from src.csv_reader import read_csv

def main():
    PATH_TO_CSV = "./data/test_data.csv"

    row_csv_data = read_csv(PATH_TO_CSV)

    print(row_csv_data)
    print(type(row_csv_data))
    print(row_csv_data.dtypes)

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
