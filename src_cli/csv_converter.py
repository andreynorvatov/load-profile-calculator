"""
Модуль для конвертации CSV файлов в формат Parquet.
"""

import pandas as pd
from pathlib import Path
from typing import Union, Optional, Dict, Any

import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"Функция {func.__name__} выполнялась {end_time - start_time:.4f} секунд")
        return result
    return wrapper

@timer
def csv_to_parquet(
    csv_path: Union[str, Path],
    parquet_path: Union[str, Path],
    delimiter: str = ",",
    encoding: str = "utf-8",
    compression: str = "snappy",
    index: bool = False,
    on_bad_lines: str = "warn",
    **read_csv_kwargs: Any
) -> Path:
    """
    Конвертирует CSV файл в Parquet формат.

    Args:
        csv_path: Путь к входному CSV файлу
        parquet_path: Путь для сохранения Parquet файла
        delimiter: Разделитель в CSV файле (по умолчанию ',')
        encoding: Кодировка CSV файла (по умолчанию 'utf-8')
        compression: Алгоритм сжатия для Parquet ('snappy', 'gzip', 'brotli', 'zstd', None)
        index: Сохранять ли индекс DataFrame в Parquet файл
        on_bad_lines: Действие при некорректных строках ('error', 'warn', 'skip')
        **read_csv_kwargs: Дополнительные параметры для pd.read_csv()

    Returns:
        Path: Путь к созданному Parquet файлу

    Raises:
        FileNotFoundError: Если CSV файл не найден
        ValueError: Если произошла ошибка при чтении или записи
    """
    csv_path = Path(csv_path)
    parquet_path = Path(parquet_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV файл не найден: {csv_path}")

    try:
        df = pd.read_csv(
            csv_path,
            delimiter=delimiter,
            encoding=encoding,
            on_bad_lines=on_bad_lines,
            **read_csv_kwargs
        )
    except Exception as e:
        raise ValueError(f"Ошибка при чтении CSV файла {csv_path}: {e}")

    parquet_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        df.to_parquet(
            parquet_path,
            compression=compression,
            index=index,
            engine='pyarrow'
        )
    except Exception as e:
        raise ValueError(f"Ошибка при записи Parquet файла {parquet_path}: {e}")

    return parquet_path


def convert_csv_directory(
    input_dir: Union[str, Path],
    output_dir: Union[str, Path],
    pattern: str = "*.csv",
    delimiter: str = ",",
    encoding: str = "utf-8",
    compression: str = "snappy",
    on_bad_lines: str = "warn",
    **read_csv_kwargs: Any
) -> Dict[str, Path]:
    """
    Конвертирует все CSV файлы в директории в Parquet формат.

    Args:
        input_dir: Директория с CSV файлами
        output_dir: Директория для сохранения Parquet файлов
        pattern: Паттерн для поиска CSV файлов (по умолчанию '*.csv')
        delimiter: Разделитель в CSV файлах
        encoding: Кодировка CSV файлов
        compression: Алгоритм сжатия для Parquet
        on_bad_lines: Действие при некорректных строках ('error', 'warn', 'skip')
        **read_csv_kwargs: Дополнительные параметры для pd.read_csv()

    Returns:
        Словарь с путями Parquet файлов и путями к созданным файлам
    """
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)

    if not input_dir.exists():
        raise FileNotFoundError(f"Директория не найдена: {input_dir}")

    csv_files = list(input_dir.glob(pattern))

    if not csv_files:
        print(f"CSV файлы не найдены в {input_dir} по паттерну '{pattern}'")
        return {}

    results = {}
    for csv_file in csv_files:
        relative_name = csv_file.relative_to(input_dir)
        parquet_file = output_dir / relative_name.with_suffix('.parquet')

        print(f"Конвертация: {csv_file} -> {parquet_file}")

        try:
            parquet_path = csv_to_parquet(
                csv_file,
                parquet_file,
                delimiter=delimiter,
                encoding=encoding,
                compression=compression,
                on_bad_lines=on_bad_lines,
                **read_csv_kwargs
            )
            results[str(csv_file)] = parquet_path
            print(f"  Успешно создан: {parquet_path}")
        except Exception as e:
            print(f"  Ошибка: {e}")

    return results


P = "artifacts/generated_stats.csv"
csv_to_parquet(P, "artifacts/test_data_zstd.parquet", compression="zstd")
csv_to_parquet(P, "artifacts/test_data_snappy.parquet", compression="snappy")
csv_to_parquet(P, "artifacts/test_data_gzip.parquet", compression="gzip")
csv_to_parquet(P, "artifacts/test_data_brotli.parquet", compression="brotli")