"""
Тесты для компонентов metrics.
"""

import pandas as pd
import pytest

from web.components.metrics import render_metric_cards
from web.components.metrics import render_summary_stats


class TestRenderMetricCards:
    """Тесты для функции render_metric_cards."""

    def test_metric_cards_display(self, mocker):
        """Тест отображения карточек метрик."""
        # Мокируем streamlit функции
        mock_metric = mocker.patch("streamlit.metric")
        mock_columns = mocker.patch("streamlit.columns")
        mock_col1 = mocker.MagicMock()
        mock_col2 = mocker.MagicMock()
        mock_columns.return_value = (mock_col1, mock_col2)

        render_metric_cards(
            total_operations=1000,
            avg_daily=500.5,
            peak_hour_mean=10,
            peak_hour_p90=11,
        )

        assert mock_columns.called
        assert mock_metric.called


class TestRenderSummaryStats:
    """Тесты для функции render_summary_stats."""

    def test_summary_stats_display(self, mocker):
        """Тест отображения сводной статистики."""
        mock_metric = mocker.patch("streamlit.metric")
        mock_columns = mocker.patch("streamlit.columns")
        mock_col1 = mocker.MagicMock()
        mock_col2 = mocker.MagicMock()
        mock_col3 = mocker.MagicMock()
        mock_columns.return_value = (mock_col1, mock_col2, mock_col3)

        df = pd.DataFrame(
            {
                "A": [10, 20, 30],
                "B": [15, 25, 35],
            },
            index=[10, 11, 12],
        )
        df.index.name = "HOUR"

        render_summary_stats(df)

        assert mock_columns.called
        assert mock_metric.called

    def test_summary_stats_empty_dataframe(self, mocker):
        """Тест с пустым DataFrame."""
        mock_error = mocker.patch("streamlit.error")

        df = pd.DataFrame()

        # Функция должна корректно обрабатывать пустой DataFrame
        with pytest.raises(ValueError):
            render_summary_stats(df)
