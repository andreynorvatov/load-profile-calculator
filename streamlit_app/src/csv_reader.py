from __future__ import annotations

from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

if TYPE_CHECKING:
    from pandas._typing import Dtype

DATE_FORMATS: tuple[str, ...] = (
    '%Y-%m-%d',
    '%Y/%m/%d',
    '%Y.%m.%d',
    '%d-%m-%Y',
    '%d/%m/%Y',
    '%d.%m.%Y',
    '%m-%d-%Y',
    '%m/%d/%Y',
    '%m.%d.%Y',
    '%Y-%m-%d %H:%M:%S',
    '%Y-%m-%dT%H:%M:%S',
    '%d.%m.%Y %H:%M:%S',
)

COLUMN_DTYPES: dict[str, Dtype] = {
    'OPERATION_CODE': 'str',
    'OPERATION_COUNT': 'float32',
    'HOUR': 'int8',
}


def parse_date_column(series: pd.Series) -> pd.Series:
    """
    Преобразует серию в datetime, пробуя различные форматы дат.

    Args:
        series: Серия с датами в строковом формате

    Returns:
        Серия с типом datetime64[ns]
    """
    for dayfirst in (False, True):
        try:
            return pd.to_datetime(series, dayfirst=dayfirst, format='mixed')
        except (ValueError, TypeError):
            continue

    return pd.to_datetime(series, errors='coerce')


def apply_column_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Применяет типы данных к колонкам DataFrame на основе их названий.

    Args:
        df: DataFrame для преобразования

    Returns:
        DataFrame с примененными типами данных
    """
    dtype_mapping: dict[str, Dtype] = {}
    date_cols: list[str] = []

    for col in df.columns:
        col_upper = col.upper()
        if col_upper == 'DATE':
            date_cols.append(col)
        elif col_upper in COLUMN_DTYPES:
            dtype_mapping[col] = COLUMN_DTYPES[col_upper]

    for col, dtype in dtype_mapping.items():
        try:
            if dtype == 'str':
                df[col] = df[col].astype(str)
            else:
                df[col] = pd.to_numeric(df[col], errors='coerce').astype(dtype)
        except Exception as e:
            st.warning(f"Не удалось преобразовать колонку '{col}' к типу {dtype}: {e}")

    for col in date_cols:
        df[col] = parse_date_column(df[col])

    return df


def read_uploaded_file(uploaded_file) -> tuple[pd.DataFrame, str]:
    """
    Читает загруженный CSV файл и возвращает DataFrame с указанными типами данных.

    Args:
        uploaded_file: Загруженный файл

    Returns:
        Кортеж из DataFrame и имени файла
    """
    df = pd.read_csv(uploaded_file, decimal=',')
    df = apply_column_types(df)

    return df, uploaded_file.name
