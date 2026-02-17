import pandas as pd

def infer_column_types(df: pd.DataFrame) -> dict[str, str]:
    """
    Определяет типы данных для колонок DataFrame на основе их названий.

    Args:
        df: DataFrame для анализа

    Returns:
        Словарь с типами данных для каждой колонки
    """
    type_mapping = {
        'OPERATION_CODE': 'str',
        'OPERATION_COUNT': 'float32',
        'HOUR': 'int8',
    }

    column_types = {}
    for col in df.columns:
        col_upper = col.upper()
        if col_upper in type_mapping:
            column_types[col] = type_mapping[col_upper]
        elif col_upper == 'DATE':
            column_types[col] = 'datetime64[ns]'
        # Остальные колонки оставляем без явного указания типа

    return column_types


def parse_date_column(series: pd.Series) -> pd.Series:
    """
    Корректно обрабатывает колонку DATE с различными форматами дат.

    Поддерживаемые форматы:
    - YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD
    - DD-MM-YYYY, DD/MM/YYYY, DD.MM.YYYY
    - MM-DD-YYYY, MM/DD/YYYY, MM.DD.YYYY
    - ISO 8601 с временем

    Args:
        series: Серия с датами в строковом формате

    Returns:
        Серия с типом datetime64[ns]
    """
    # Попытка автоматического определения формата
    try:
        return pd.to_datetime(series, dayfirst=False, infer_datetime_format=True)
    except (ValueError, TypeError):
        pass

    # Если не удалось, пробуем с dayfirst=True
    try:
        return pd.to_datetime(series, dayfirst=True, infer_datetime_format=True)
    except (ValueError, TypeError):
        pass

    # Перебор явных форматов
    date_formats = [
        '%Y-%m-%d',  # 2024-01-15
        '%Y/%m/%d',  # 2024/01/15
        '%Y.%m.%d',  # 2024.01.15
        '%d-%m-%Y',  # 15-01-2024
        '%d/%m/%Y',  # 15/01/2024
        '%d.%m.%Y',  # 15.01.2024
        '%m-%d-%Y',  # 01-15-2024
        '%m/%d/%Y',  # 01/15/2024
        '%m.%d.%Y',  # 01.15.2024
        '%Y-%m-%d %H:%M:%S',  # 2024-01-15 10:30:00
        '%Y-%m-%dT%H:%M:%S',  # ISO 8601
        '%d.%m.%Y %H:%M:%S',  # 15.01.2024 10:30:00
    ]

    for fmt in date_formats:
        try:
            return pd.to_datetime(series, format=fmt)
        except (ValueError, TypeError):
            continue

    # Если ничего не подошло, используем pd.to_datetime с errors='coerce'
    # для преобразования некорректных значений в NaT
    return pd.to_datetime(series, errors='coerce')


def apply_column_types(df: pd.DataFrame, column_types: dict[str, str]) -> pd.DataFrame:
    """
    Применяет указанные типы данных к колонкам DataFrame.

    Args:
        df: DataFrame для преобразования
        column_types: Словарь с типами данных для колонок

    Returns:
        DataFrame с примененными типами данных
    """
    df = df.copy()

    for col, dtype in column_types.items():
        if col not in df.columns:
            continue

        try:
            if dtype == 'str':
                df[col] = df[col].astype(str)
            elif dtype == 'datetime64[ns]':
                df[col] = parse_date_column(df[col])
            elif dtype == 'float32':
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('float32')
            elif dtype == 'int8':
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('int8')
            else:
                df[col] = df[col].astype(dtype)
        except Exception as e:
            st.warning(f"Не удалось преобразовать колонку '{col}' к типу {dtype}: {e}")

    return df


def read_uploaded_file(uploaded_file) -> tuple[pd.DataFrame, str]:
    """Читает загруженный CSV файл и возвращает DataFrame с указанными типами данных и имя файла."""
    df = pd.read_csv(
        uploaded_file,
        decimal=',',
    )

    # Определение и применение типов данных
    column_types = infer_column_types(df)
    df = apply_column_types(df, column_types)

    return df, uploaded_file.name

