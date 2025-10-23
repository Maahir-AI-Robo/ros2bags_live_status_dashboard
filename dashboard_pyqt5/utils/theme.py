"""
Theme Manager

Manages light/dark themes and styling.
"""

import logging
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

logger = logging.getLogger(__name__)

DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #2b2b2b;
    color: #e0e0e0;
}

QMenuBar {
    background-color: #2b2b2b;
    color: #e0e0e0;
    border-bottom: 1px solid #1e1e1e;
}

QMenuBar::item:selected {
    background-color: #3d3d3d;
}

QMenu {
    background-color: #2b2b2b;
    color: #e0e0e0;
    border: 1px solid #1e1e1e;
}

QMenu::item:selected {
    background-color: #3d3d3d;
}

QPushButton {
    background-color: #3d3d3d;
    color: #e0e0e0;
    border: 1px solid #1e1e1e;
    border-radius: 4px;
    padding: 4px;
}

QPushButton:hover {
    background-color: #4d4d4d;
}

QPushButton:pressed {
    background-color: #2d2d2d;
}

QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #1e1e1e;
    color: #e0e0e0;
    border: 1px solid #3d3d3d;
    border-radius: 3px;
    padding: 4px;
}

QTableWidget, QTableWidgetItem {
    background-color: #2b2b2b;
    color: #e0e0e0;
    gridline-color: #3d3d3d;
}

QHeaderView::section {
    background-color: #3d3d3d;
    color: #e0e0e0;
    padding: 4px;
    border: none;
}

QDockWidget {
    background-color: #2b2b2b;
    color: #e0e0e0;
    titlebar-close-icon: url();
}

QDockWidget::title {
    background-color: #3d3d3d;
    color: #e0e0e0;
    padding: 4px;
}

QTabWidget::pane {
    border: none;
}

QTabBar::tab {
    background-color: #3d3d3d;
    color: #e0e0e0;
    padding: 6px 20px;
    border: 1px solid #1e1e1e;
}

QTabBar::tab:selected {
    background-color: #2b2b2b;
    border-bottom: 2px solid #0d7377;
}

QScrollBar:vertical {
    background-color: #2b2b2b;
    width: 12px;
}

QScrollBar::handle:vertical {
    background-color: #3d3d3d;
    border-radius: 6px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4d4d4d;
}
"""

LIGHT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f5f5f5;
    color: #2b2b2b;
}

QPushButton {
    background-color: #e0e0e0;
    color: #2b2b2b;
    border: 1px solid #b0b0b0;
    border-radius: 4px;
    padding: 4px;
}

QPushButton:hover {
    background-color: #f0f0f0;
}

QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #ffffff;
    color: #2b2b2b;
    border: 1px solid #d0d0d0;
    border-radius: 3px;
}
"""


class ThemeManager:
    """Manages application themes"""
    
    _instance = None
    _current_theme = "dark"
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def apply_theme(self, app: QApplication, theme: str = "dark"):
        """Apply theme to application"""
        
        if theme == "dark":
            app.setStyle('Fusion')
            app.setStyleSheet(DARK_STYLESHEET)
            ThemeManager._current_theme = "dark"
            logger.info("Applied dark theme")
        elif theme == "light":
            app.setStyle('Fusion')
            app.setStyleSheet(LIGHT_STYLESHEET)
            ThemeManager._current_theme = "light"
            logger.info("Applied light theme")
    
    def toggle_theme(self):
        """Toggle between themes"""
        
        if ThemeManager._current_theme == "dark":
            ThemeManager._current_theme = "light"
        else:
            ThemeManager._current_theme = "dark"
        
        logger.info(f"Toggled to {ThemeManager._current_theme} theme")
    
    @staticmethod
    def get_current_theme() -> str:
        """Get current theme name"""
        
        return ThemeManager._current_theme
