import pandas as pd
from pathlib import Path
from typing import Union


def _read_csv_file(filepath: Union[str, Path], on_bad_lines: str = "warn", delimiter: str = ",") -> pd.DataFrame:
    filepath = Path(filepath)

    if not filepath.exists():
        raise FileNotFoundError(f"Файл не найден: {filepath}")

    try:
        df = pd.read_csv(
            filepath,
            decimal=',',
            on_bad_lines=on_bad_lines,
            delimiter=delimiter
        )
    except pd.errors.EmptyDataError:
        raise pd.errors.EmptyDataError(f"Файл пустой: {filepath}")
    except Exception as e:
        raise ValueError(f"Ошибка при чтении CSV файла: {e}")

    return df


def _convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df = df.astype({
        "OPERATION_CODE": "string",
        "OPERATION_COUNT": "float32",
        "HOUR": "int8",
    })

    df["DATE"] = pd.to_datetime(df["DATE"], format="%d.%m.%Y", errors='coerce')

    return df


def _convert_data_types_v2(
    df: pd.DataFrame,
    type_mapping: dict = None,
    datetime_formats: list = None,
    numeric_threshold: float = 0.5,
    date_detection: bool = True,
    infer_ints: bool = True
) -> pd.DataFrame:
    df = df.copy()
    
    if type_mapping:
        for col, dtype in type_mapping.items():
            if col in df.columns:
                try:
                    if dtype in ['datetime', 'datetime64[ns]']:
                        df[col] = pd.to_datetime(df[col], errors='coerce')
                    else:
                        df[col] = df[col].astype(dtype)
                except Exception:
                    continue
        return df
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            continue
        
        numeric_series = pd.to_numeric(df[col], errors='coerce')
        non_nan_ratio = numeric_series.notna().mean()
        
        if non_nan_ratio >= numeric_threshold:
            if infer_ints and (numeric_series % 1 == 0).all():
                int_min, int_max = numeric_series.min(), numeric_series.max()
                if int_min >= -128 and int_max <= 127:
                    df[col] = numeric_series.astype('int8')
                elif int_min >= -32768 and int_max <= 32767:
                    df[col] = numeric_series.astype('int16')
                elif int_min >= -2147483648 and int_max <= 2147483647:
                    df[col] = numeric_series.astype('int32')
                else:
                    df[col] = numeric_series.astype('int64')
            else:
                df[col] = numeric_series.astype('float32')
            continue
        
        if date_detection:
            for fmt in datetime_formats or ['%d.%m.%Y', '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y']:
                try:
                    parsed = pd.to_datetime(df[col], format=fmt, errors='coerce')
                    if parsed.notna().mean() >= numeric_threshold:
                        df[col] = parsed
                        break
                except Exception:
                    continue
        
        df[col] = df[col].astype('string')
    
    return df


def read_csv(filepath: Union[str, Path], on_bad_lines: str = "warn", delimiter: str = ",") -> pd.DataFrame:
    df = _read_csv_file(filepath, on_bad_lines, delimiter)
    df = _convert_data_types(df)
    return df
