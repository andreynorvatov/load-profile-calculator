from __future__ import annotations

from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

if TYPE_CHECKING:
    from pandas._typing import Dtype

# Оптимизированные типы данных для колонок
COLUMN_DTYPES: dict[str, Dtype] = {
    'OPERATION_CODE': 'string',
    'OPERATION_COUNT': 'float32',
    'HOUR': 'int8',
}


def read_uploaded_file(uploaded_file) -> tuple[pd.DataFrame, str]:
    """
    Читает загруженный CSV файл и возвращает DataFrame с оптимизированными типами данных.

    Args:
        uploaded_file: Загруженный файл

    Returns:
        Кортеж из DataFrame и имени файла
    """
    # Читаем CSV с указанием типов и парсингом дат
    df = pd.read_csv(
        uploaded_file,
        decimal=',',
        dtype=COLUMN_DTYPES,
        parse_dates=['DATE'],
        dayfirst=True,
        format='%d.%m.%Y',
        on_bad_lines='warn'
    )

    # Возвращаем копию для безопасности
    return df, uploaded_file.name
