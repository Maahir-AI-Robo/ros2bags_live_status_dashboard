"""
PyQt5 Dashboard - Unit Tests

Comprehensive tests for dashboard components:
- Widget tests
- API client tests
- Theme tests
- Plugin system tests
"""

import pytest
from PyQt5.QtWidgets import QApplication
from PyQt5.QtTest import QSignalSpy
from unittest.mock import Mock, patch, MagicMock
import sys

# Make sure QApplication exists
if not QApplication.instance():
    app = QApplication(sys.argv)


class TestAPIClient:
    """Test EdgeServerClient"""
    
    @patch('requests.Session.get')
    def test_health_check_success(self, mock_get):
        """Test successful health check"""
        from dashboard_pyqt5.api import EdgeServerClient
        
        mock_response = Mock()
        mock_response.json.return_value = {"status": "ok"}
        mock_get.return_value = mock_response
        
        client = EdgeServerClient()
        result = client.health_check()
        
        assert result["status"] == "ok"
    
    @patch('requests.Session.get')
    def test_get_sessions(self, mock_get):
        """Test getting sessions list"""
        from dashboard_pyqt5.api import EdgeServerClient
        
        mock_response = Mock()
        mock_response.json.return_value = [
            {"session_id": "session-1", "status": "recording"},
            {"session_id": "session-2", "status": "stopped"}
        ]
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        client = EdgeServerClient()
        sessions = client.get_sessions()
        
        assert len(sessions) == 2
        assert sessions[0]["session_id"] == "session-1"
    
    @patch('requests.Session.post')
    def test_recorder_control(self, mock_post):
        """Test recorder control"""
        from dashboard_pyqt5.api import EdgeServerClient
        
        mock_response = Mock()
        mock_response.json.return_value = {"success": True}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        client = EdgeServerClient()
        result = client.recorder_control("START", "session-1")
        
        assert result["success"] is True


class TestThemeManager:
    """Test theme management"""
    
    def test_theme_toggle(self):
        """Test theme toggling"""
        from dashboard_pyqt5.utils.theme import ThemeManager
        
        manager = ThemeManager()
        initial = manager.get_current_theme()
        
        manager.toggle_theme()
        toggled = manager.get_current_theme()
        
        assert initial != toggled
    
    def test_dark_theme_colors(self):
        """Test dark theme color palette"""
        from dashboard_pyqt5.themes.colors import DARK_COLORS
        
        assert DARK_COLORS.primary == "#0d7377"
        assert DARK_COLORS.background == "#2b2b2b"
        assert DARK_COLORS.error == "#ff6b6b"


class TestSessionTab:
    """Test SessionTabWidget"""
    
    def test_session_tab_creation(self):
        """Test creating a session tab"""
        from dashboard_pyqt5.widgets.session_tab import SessionTabWidget
        
        mock_client = Mock()
        tab = SessionTabWidget(mock_client)
        
        assert tab.is_recording is False
        assert tab.api_client == mock_client


class TestMetricsChart:
    """Test MetricsChartWidget"""
    
    def test_metrics_update(self):
        """Test updating metrics"""
        from dashboard_pyqt5.widgets.metrics_chart import MetricsChartWidget
        
        mock_client = Mock()
        chart = MetricsChartWidget(mock_client)
        
        metrics = {
            'message_rate_hz': 100,
            'throughput_mbps': 5.5,
            'buffer_occupancy_pct': 45.0,
            'upload_speed_mbps': 12.3
        }
        
        chart.update_metrics(metrics)
        
        assert len(chart.timestamps) == 1
        assert list(chart.message_rate)[0] == 100


class TestConfigLoader:
    """Test configuration loading"""
    
    def test_load_default_config(self):
        """Test loading default config"""
        from dashboard_pyqt5.utils.config import load_config
        
        config = load_config(config_file=None)
        
        assert "server_url" in config
        assert config["server_url"] == "http://localhost:8000"
    
    def test_default_theme(self):
        """Test default theme in config"""
        from dashboard_pyqt5.utils.config import load_config
        
        config = load_config(config_file=None)
        
        assert "theme" in config


class TestPluginSystem:
    """Test plugin framework"""
    
    def test_plugin_manager_creation(self):
        """Test creating plugin manager"""
        from dashboard_pyqt5.plugins.base import PluginManager
        
        manager = PluginManager()
        
        assert manager.plugins == {}
        assert len(manager.list_plugins()) == 0


class TestLogging:
    """Test logging setup"""
    
    def test_logger_setup(self):
        """Test logger initialization"""
        from dashboard_pyqt5.utils.logger import setup_logging
        from pathlib import Path
        import tempfile
        
        with tempfile.NamedTemporaryFile(delete=False) as f:
            log_file = f.name
        
        logger = setup_logging(log_file)
        logger.info("Test message")
        
        # Verify logger was created
        assert logger is not None


# Integration tests

class TestDashboardIntegration:
    """Integration tests for dashboard"""
    
    @patch('requests.Session.get')
    def test_dashboard_startup(self, mock_get):
        """Test dashboard startup flow"""
        from dashboard_pyqt5.ui.main_window import MainWindow
        
        mock_response = Mock()
        mock_response.json.return_value = {"status": "ok"}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Create main window (don't show)
        window = MainWindow()
        
        assert window.tab_widget is not None
        assert window.api_client is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
