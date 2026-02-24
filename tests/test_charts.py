"""
Тесты для компонентов charts.
"""

import pandas as pd
import pytest

from web.components.charts import render_hourly_chart
from web.components.charts import render_operation_chart


class TestRenderHourlyChart:
    """Тесты для функции render_hourly_chart."""

    def test_hourly_chart_with_data(self, mocker):
        """Тест графика с данными."""
        mock_plotly_chart = mocker.patch("streamlit.plotly_chart")

        df = pd.DataFrame(
            {
                "HOUR": list(range(24)),
                "2026-02-10": [10] * 24,
                "2026-02-11": [15] * 24,
                "Ср.знач": [12.5] * 24,
                "90%": [20] * 24,
            }
        )
        df.set_index("HOUR", inplace=True)

        render_hourly_chart(df, excluded_days=[])

        assert mock_plotly_chart.called

    def test_hourly_chart_with_excluded_days(self, mocker):
        """Тест графика с исключёнными днями."""
        mock_plotly_chart = mocker.patch("streamlit.plotly_chart")

        df = pd.DataFrame(
            {
                "HOUR": list(range(24)),
                "2026-02-10": [10] * 24,
                "2026-02-11": [15] * 24,
                "Ср.знач": [12.5] * 24,
                "90%": [20] * 24,
            }
        )
        df.set_index("HOUR", inplace=True)

        render_hourly_chart(df, excluded_days=["2026-02-10"])

        assert mock_plotly_chart.called

    def test_hourly_chart_no_data(self, mocker):
        """Тест графика без данных."""
        mock_info = mocker.patch("streamlit.info")

        df = pd.DataFrame(
            {
                "HOUR": list(range(24)),
                "Ср.знач": [12.5] * 24,
                "90%": [20] * 24,
            }
        )
        df.set_index("HOUR", inplace=True)

        render_hourly_chart(df, excluded_days=[])

        mock_info.assert_called_with("Нет данных для построения графика")


class TestRenderOperationChart:
    """Тесты для функции render_operation_chart."""

    def test_operation_chart_with_data(self, mocker):
        """Тест графика операций с данными."""
        mock_plotly_chart = mocker.patch("streamlit.plotly_chart")

        df = pd.DataFrame(
            {
                "HOUR": list(range(24)),
                "/api/v1/products": [10] * 24,
                "/api/v1/orders": [15] * 24,
                "/api/v1/users": [20] * 24,
            }
        )
        df.set_index("HOUR", inplace=True)

        render_operation_chart(df, top_n=2)

        assert mock_plotly_chart.called

    def test_operation_chart_top_n(self, mocker):
        """Тест выбора топ-N операций."""
        mock_plotly_chart = mocker.patch("streamlit.plotly_chart")

        df = pd.DataFrame(
            {
                "HOUR": list(range(24)),
                "A": [100] * 24,
                "B": [50] * 24,
                "C": [25] * 24,
                "D": [10] * 24,
            }
        )
        df.set_index("HOUR", inplace=True)

        render_operation_chart(df, top_n=2)

        assert mock_plotly_chart.called

    def test_operation_chart_empty_dataframe(self, mocker):
        """Тест с пустым DataFrame."""
        df = pd.DataFrame()

        with pytest.raises((KeyError, IndexError)):
            render_operation_chart(df, top_n=2)
