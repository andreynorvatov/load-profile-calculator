"""
Тесты для модуля чтения данных.
"""

from io import BytesIO

import pandas as pd
import pytest

from src.core.reader import read_csv
from src.core.reader import read_uploaded_file


class MockUploadedFile:
    """Мокированный загруженный файл для Streamlit."""

    def __init__(self, content: str, name: str = "test.csv"):
        self.content = content.encode("utf-8")
        self.name = name
        self._buffer = BytesIO(self.content)

    def read(self, size: int = -1):
        """Читает содержимое файла."""
        return self._buffer.read(size)

    def seek(self, pos: int):
        """Перемещает указатель в файле."""
        return self._buffer.seek(pos)


class TestReadUploadedFile:
    """Тесты для функции read_uploaded_file."""

    def test_read_valid_csv(self):
        """Тест чтения валидного CSV."""
        csv_content = """OPERATION_CODE,OPERATION_COUNT,DATE,HOUR
A,10,10.02.2026,10
B,20,11.02.2026,11"""

        uploaded_file = MockUploadedFile(csv_content)
        df, filename = read_uploaded_file(uploaded_file)

        assert filename == "test.csv"
        assert len(df) == 2
        assert "OPERATION_CODE" in df.columns
        assert "OPERATION_COUNT" in df.columns
        assert pd.api.types.is_datetime64_any_dtype(df["DATE"])

    def test_float_values_with_comma_decimal(self):
        """Тест числовых значений с запятой как десятичным разделителем."""
        csv_content = """OPERATION_CODE,OPERATION_COUNT,DATE,HOUR
A,"10,5",10.02.2026,10
B,"20,7",11.02.2026,11"""

        uploaded_file = MockUploadedFile(csv_content)
        df, _ = read_uploaded_file(uploaded_file)

        # Проверяем, что значения корректно прочитаны
        assert df["OPERATION_COUNT"].dtype == "float32"


class TestReadCsv:
    """Тесты для функции read_csv."""

    def test_read_csv_file(self, tmp_path):
        """Тест чтения CSV файла с диска."""
        csv_content = """OPERATION_CODE,OPERATION_COUNT,DATE,HOUR
A,10,10.02.2026,10
B,20,11.02.2026,11"""

        file_path = tmp_path / "test.csv"
        file_path.write_text(csv_content)

        df = read_csv(str(file_path))

        assert len(df) == 2
        assert pd.api.types.is_datetime64_any_dtype(df["DATE"])

    def test_file_not_found(self):
        """Тест несуществующего файла."""
        with pytest.raises(FileNotFoundError):
            read_csv("/nonexistent/path/file.csv")
