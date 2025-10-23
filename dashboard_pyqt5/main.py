"""
Main Dashboard Application Entry Point

Initializes and runs the PyQt5 dashboard with all features:
- Real-time monitoring
- Session management
- Data visualization
- Advanced analytics
"""

import sys
import logging
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

from dashboard_pyqt5.ui.main_window import MainWindow
from dashboard_pyqt5.utils.logger import setup_logging
from dashboard_pyqt5.utils.config import load_config
from dashboard_pyqt5.utils.theme import ThemeManager

# Setup logging
log_dir = Path(__file__).parent / "logs"
log_dir.mkdir(exist_ok=True)
logger = setup_logging(str(log_dir / "dashboard.log"))


def main():
    """Initialize and run the dashboard application."""
    
    # Load configuration
    try:
        config = load_config()
        logger.info(f"Loaded config from {config.config_file}")
    except Exception as e:
        logger.warning(f"Could not load config: {e}. Using defaults.")
        config = None
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("ROS2 Recording Dashboard")
    app.setApplicationVersion("1.0.0")
    
    # Apply theme
    theme_manager = ThemeManager()
    theme = config.get("theme", "dark") if config else "dark"
    theme_manager.apply_theme(app, theme)
    
    # Create main window
    window = MainWindow(config=config)
    window.show()
    
    logger.info("Dashboard started successfully")
    
    # Run event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
