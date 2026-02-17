"""
Утилиты для загрузки и обработки данных в Streamlit приложении.
"""

import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Tuple, Optional
import sys

# Добавляем корневую директорию проекта в path для импорта модулей src_cli
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src_cli.csv_reader import read_csv
from src_cli.aggregation import (
    aggregate_by_hour_and_day,
    calculate_daily_statistics,
    get_mean_and_p90,
    find_hours_by_stats,
    get_hourly_values_for_stats
)


@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    """
    Загружает данные из CSV файла с кэшированием.
    
    Args:
        filepath: Путь к CSV файлу
        
    Returns:
        DataFrame с загруженными данными
    """
    try:
        df = read_csv(filepath)
        return df
    except Exception as e:
        st.error(f"Ошибка при загрузке данных: {e}")
        return pd.DataFrame()


def validate_data(df: pd.DataFrame) -> Tuple[bool, list]:
    """
    Проверяет корректность данных для анализа.
    
    Args:
        df: DataFrame для проверки
        
    Returns:
        Tuple[bool, list]: (is_valid, список ошибок)
    """
    errors = []
    
    if df.empty:
        errors.append("DataFrame пустой")
        return False, errors
    
    required_columns = ['DATE', 'HOUR', 'OPERATION_COUNT']
    for col in required_columns:
        if col not in df.columns:
            errors.append(f"Отсутствует колонка '{col}'")
    
    if 'DATE' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['DATE']):
        errors.append("Колонка 'DATE' должна быть типа datetime")
    
    if 'HOUR' in df.columns and not pd.api.types.is_numeric_dtype(df['HOUR']):
        errors.append("Колонка 'HOUR' должна быть числовой")
    
    if 'OPERATION_COUNT' in df.columns and not pd.api.types.is_numeric_dtype(df['OPERATION_COUNT']):
        errors.append("Колонка 'OPERATION_COUNT' должна быть числовой")
    
    return len(errors) == 0, errors


def get_sample_data_path() -> str:
    """Возвращает путь к тестовым данным."""
    return str(project_root / "data" / "test_data.csv")
