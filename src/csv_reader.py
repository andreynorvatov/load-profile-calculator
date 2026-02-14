import pandas as pd
from pathlib import Path
from typing import Union


def read_csv(filepath: Union[str, Path], on_bad_lines: str = "warn", delimiter: str=",") -> pd.DataFrame:

    filepath = Path(filepath)

    if not filepath.exists():
        raise FileNotFoundError(f"Файл не найден: {filepath}")

    # Читаем CSV файл
    try:
        df = pd.read_csv(
            filepath,
            dtype={
                "OPERATION_CODE": "string",
                "OPERATION_COUNT": "float32",
                # "DATE": "string",
                "HOUR": "int8",
            },
            parse_dates=["DATE"],
            date_format="%d.%m.%Y",
            decimal=',',
            on_bad_lines=on_bad_lines,
            delimiter=delimiter
        )

    except pd.errors.EmptyDataError:
        raise pd.errors.EmptyDataError(f"Файл пустой: {filepath}")
    except Exception as e:
        raise ValueError(f"Ошибка при чтении CSV файла: {e}")
    
    return df
