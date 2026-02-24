"""
Тесты для менеджера состояния приложения.
"""

import pandas as pd

from src.state import AppState


class TestAppState:
    """Тесты для класса AppState."""

    def test_init_sets_defaults(self, mocker):
        """Тест инициализации значений по умолчанию."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        app_state.init()

        assert mock_session_state["ROW_DATAFRAME"] is None
        assert mock_session_state["ROW_DATA_FILENAME"] == ""
        assert mock_session_state["FILTERED_DATAFRAME"] is None
        assert mock_session_state["NOT_SUITABLE_DAYS"] == []
        assert mock_session_state["REMOVE_WEEKENDS_ENABLED"] is False
        assert mock_session_state["REMOVED_OPERATION_CODES"] == []
        assert mock_session_state["REMOVED_DAYS"] == []

    def test_row_dataframe_property(self, mocker):
        """Тест свойства row_dataframe."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        df = pd.DataFrame({"A": [1, 2, 3]})
        app_state.row_dataframe = df

        assert mock_session_state["ROW_DATAFRAME"] is df
        assert app_state.row_dataframe is df

    def test_remove_weekends_enabled_property(self, mocker):
        """Тест свойства remove_weekends_enabled."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        app_state.remove_weekends_enabled = True

        assert mock_session_state["REMOVE_WEEKENDS_ENABLED"] is True
        assert app_state.remove_weekends_enabled is True

    def test_not_suitable_days_property(self, mocker):
        """Тест свойства not_suitable_days."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        app_state.not_suitable_days = ["2026-02-10", "2026-02-11"]

        assert mock_session_state["NOT_SUITABLE_DAYS"] == ["2026-02-10", "2026-02-11"]
        assert app_state.not_suitable_days == ["2026-02-10", "2026-02-11"]

    def test_clear_resets_all_keys(self, mocker):
        """Тест очистки состояния."""
        mock_session_state = mocker.patch(
            "streamlit.session_state",
            {
                "ROW_DATAFRAME": pd.DataFrame({"A": [1]}),
                "ROW_DATA_FILENAME": "test.csv",
                "NOT_SUITABLE_DAYS": ["2026-02-10"],
            },
        )

        app_state = AppState()
        app_state.clear()

        assert mock_session_state["ROW_DATAFRAME"] is None
        assert mock_session_state["ROW_DATA_FILENAME"] == ""
        assert mock_session_state["NOT_SUITABLE_DAYS"] == []

    def test_reset_filters_clears_filter_settings(self, mocker):
        """Тест сброса фильтров."""
        mock_session_state = mocker.patch(
            "streamlit.session_state",
            {
                "REMOVE_WEEKENDS_ENABLED": True,
                "REMOVED_OPERATION_CODES": ["A", "B"],
                "REMOVED_DAYS": ["2026-02-10"],
                "NOT_SUITABLE_DAYS": ["2026-02-11"],
                "UNIQUE_OPERATION_CODES": ["A"],
                "ALL_UNIQUE_DATES": ["2026-02-10"],
            },
        )

        app_state = AppState()
        app_state.reset_filters()

        assert mock_session_state["REMOVE_WEEKENDS_ENABLED"] is False
        assert mock_session_state["REMOVED_OPERATION_CODES"] == []
        assert mock_session_state["REMOVED_DAYS"] == []
        assert mock_session_state["NOT_SUITABLE_DAYS"] == []
        assert mock_session_state["UNIQUE_OPERATION_CODES"] is None
        assert mock_session_state["ALL_UNIQUE_DATES"] is None

    def test_aggregation_method_property(self, mocker):
        """Тест свойства aggregation_method."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        app_state.aggregation_method = "p90"

        assert mock_session_state["AGGREGATION_METHOD"] == "p90"
        assert app_state.aggregation_method == "p90"

    def test_intensity_range_properties(self, mocker):
        """Тест свойств диапазона интенсивности."""
        mock_session_state = mocker.patch("streamlit.session_state", {})

        app_state = AppState()
        app_state.intensity_min_range = 100.0
        app_state.intensity_max_range = 500.0

        assert mock_session_state["INTENSITY_MIN_RANGE"] == 100.0
        assert mock_session_state["INTENSITY_MAX_RANGE"] == 500.0
        assert app_state.intensity_min_range == 100.0
        assert app_state.intensity_max_range == 500.0
