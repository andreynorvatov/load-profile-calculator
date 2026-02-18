"""
Чтение данных из CSV файлов.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pandas as pd

if TYPE_CHECKING:
    pass

from src.config import COLUMN_DTYPES


def read_csv(filepath: str) -> pd.DataFrame:
    """
    Читает CSV файл и возвращает DataFrame с оптимизированными типами данных.

    Args:
        filepath: Путь к CSV файлу

    Returns:
        DataFrame с загруженными данными

    Raises:
        FileNotFoundError: Если файл не найден
        ValueError: Если файл пустой или некорректный
    """
    df = pd.read_csv(
        filepath,
        sep=";",
        decimal=",",
        dtype=COLUMN_DTYPES,
        on_bad_lines="warn",
    )

    # Парсинг дат с указанием формата для производительности
    df["DATE"] = pd.to_datetime(
        df["DATE"], format="%d.%m.%Y", dayfirst=True, errors="coerce"
    )

    return df


def read_uploaded_file(uploaded_file) -> tuple[pd.DataFrame, str]:
    """
    Читает загруженный CSV файл и возвращает DataFrame с оптимизированными типами данных.

    Args:
        uploaded_file: Загруженный файл (Streamlit UploadedFile)

    Returns:
        Кортеж из DataFrame и имени файла

    Raises:
        ValueError: Если файл пустой или некорректный
    """
    df = pd.read_csv(
        uploaded_file,
        sep=";",
        decimal=",",
        dtype=COLUMN_DTYPES,
        on_bad_lines="warn",
    )

    df["DATE"] = pd.to_datetime(
        df["DATE"], format="%d.%m.%Y", dayfirst=True, errors="coerce"
    )

    return df.copy(), uploaded_file.name
