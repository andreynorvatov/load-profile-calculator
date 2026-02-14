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


def read_csv(filepath: Union[str, Path], on_bad_lines: str = "warn", delimiter: str = ",") -> pd.DataFrame:
    df = _read_csv_file(filepath, on_bad_lines, delimiter)
    df = _convert_data_types(df)
    return df
