"""
Enhanced Demo Dashboard - Main Entry Point

Standalone demo application with full data display and working buttons.
Shows all mock data in real-time with simulated updates.
"""

import sys
import logging
from pathlib import Path
from datetime import datetime, timedelta
import random

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
    QDockWidget, QToolBar, QStatusBar, QMessageBox, QProgressBar, QSplitter,
    QDialog, QSpinBox, QComboBox, QCheckBox, QFormLayout
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QObject, QSize, QDateTime
from PyQt5.QtGui import QFont, QColor, QIcon, QPixmap

# Try to import charts, but make it optional
try:
    from PyQt5.QtChart import QChart, QChartView, QLineSeries, QDateTimeAxis, QValueAxis
    CHARTS_AVAILABLE = True
except ImportError:
    CHARTS_AVAILABLE = False

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dashboard_pyqt5.utils.logger import setup_logging
from dashboard_pyqt5.utils.theme import ThemeManager
from demo_dashboard.mock_data import DemoDataGenerator
from demo_dashboard.mock_api import MockAPIClient

# Setup logging
log_dir = Path(__file__).parent / "logs"
log_dir.mkdir(exist_ok=True, parents=True)
logger = setup_logging(str(log_dir / "demo_dashboard.log"))


class StatusIndicator(QWidget):
    """LED-style status indicator widget"""
    
    def __init__(self, label: str, size: int = 16):
        super().__init__()
        self.label = label
        self.size = size
        self.status = False  # False = red (off), True = green (on)
        self.color = QColor("#ff0000")
        self.setMinimumSize(size, size)
        self.setMaximumSize(size, size)
    
    def set_status(self, status: bool):
        """Set status"""
        self.status = status
        self.color = QColor("#00ff00") if status else QColor("#ff0000")
        self.update()
    
    def paintEvent(self, event):
        """Paint the indicator"""
        from PyQt5.QtGui import QPainter
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(self.color)
        painter.setPen(QColor("#000000"))
        painter.drawEllipse(2, 2, self.size - 4, self.size - 4)


class DataUpdateWorker(QThread):
    """Background worker for updating data"""
    
    data_updated = pyqtSignal(dict)
    
    def __init__(self, mock_api):
        super().__init__()
        self.mock_api = mock_api
        self.running = True
    
    def run(self):
        """Run update loop"""
        while self.running:
            try:
                # Get updated data
                data = {
                    'sessions': self.mock_api.get_sessions(),
                    'metrics': self.mock_api.get_metrics(),
                    'alerts': self.mock_api.get_alerts(),
                    'logs': self.mock_api.get_logs(),
                    'topics': self.mock_api.get_topics(),
                }
                self.data_updated.emit(data)
            except Exception as e:
                logger.error(f"Error updating data: {e}")
            
            self.msleep(500)  # Update every 500ms
    
    def stop(self):
        """Stop the worker"""
        self.running = False
        self.wait()


class EnhancedDemoMainWindow(QMainWindow):
    """Enhanced demo window with full data display and working buttons"""
    
    def __init__(self):
        super().__init__()
        
        # Set application-wide dark theme stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QMenuBar {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
            }
            QMenuBar::item:selected {
                background-color: #2196F3;
            }
            QMenu {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
            }
            QMenu::item:selected {
                background-color: #2196F3;
            }
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0d47a1;
            }
            QPushButton:pressed {
                background-color: #1565c0;
            }
        """)
        
        logger.info("Initializing enhanced demo dashboard...")
        
        # Generate demo data
        demo_gen = DemoDataGenerator()
        self.demo_data = demo_gen.get_all_demo_data()
        self.mock_api = MockAPIClient(self.demo_data, enable_delays=False)
        
        # State tracking
        self.current_session = None
        self.is_recording = False
        self.metrics_history = {
            'timestamp': [],
            'data_rate': [],
            'message_rate': [],
            'cpu': [],
            'memory': [],
        }
        
        # Setup window
        self.setWindowTitle("🎭 ROS2 Recording Dashboard - ENHANCED DEMO MODE")
        self.setGeometry(50, 50, 1800, 1200)
        self.setMinimumSize(QSize(1400, 900))
        
        # Setup UI
        self._setup_ui()
        self._setup_toolbar()
        self._setup_docks()
        
        # Setup update worker
        self.worker = DataUpdateWorker(self.mock_api)
        self.worker.data_updated.connect(self._on_data_updated)
        self.worker.start()
        
        # Setup local timer for UI updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._periodic_update)
        self.update_timer.start(500)
        
        # Load initial data
        self._load_initial_data()
        
        logger.info("Demo dashboard fully initialized")
    
    def _setup_ui(self):
        """Setup main UI with tabs"""
        
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QTabBar::tab {
                background-color: #1e1e1e;
                color: #ffffff;
                padding: 8px 20px;
                border: 1px solid #444;
                border-bottom: none;
                border-radius: 4px 4px 0 0;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #2b2b2b;
                border-bottom: 2px solid #2196F3;
                color: #2196F3;
                font-weight: bold;
            }
            QTabWidget::pane {
                border: 1px solid #444;
                background-color: #2b2b2b;
            }
        """)
        
        # Tab 1: Dashboard
        self.tab_dashboard = self._create_dashboard_tab()
        self.tab_widget.addTab(self.tab_dashboard, "📊 Dashboard")
        
        # Tab 2: Sessions
        self.tab_sessions = self._create_sessions_tab()
        self.tab_widget.addTab(self.tab_sessions, "📁 Sessions")
        
        # Tab 3: Metrics
        self.tab_metrics = self._create_metrics_tab()
        self.tab_widget.addTab(self.tab_metrics, "📈 Metrics")
        
        # Tab 4: Alerts
        self.tab_alerts = self._create_alerts_tab()
        self.tab_widget.addTab(self.tab_alerts, "⚠️ Alerts")
        
        # Tab 5: Logs
        self.tab_logs = self._create_logs_tab()
        self.tab_widget.addTab(self.tab_logs, "📝 Logs")
        
        # Tab 6: Topics
        self.tab_topics = self._create_topics_tab()
        self.tab_widget.addTab(self.tab_topics, "📡 Topics")
        
        layout.addWidget(self.tab_widget)
        self.setCentralWidget(central)
    
    def _create_dashboard_tab(self):
        """Create main dashboard tab"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Apply dark background to widget
        widget.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QProgressBar {
                background-color: #1e1e1e;
                border: 1px solid #444;
                border-radius: 3px;
                color: #fff;
            }
            QProgressBar::chunk {
                background-color: #2196F3;
                border-radius: 3px;
            }
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                border: 1px solid #444;
                font-family: monospace;
                font-size: 10px;
            }
        """)
        
        # Status section
        status_group = QWidget()
        status_layout = QHBoxLayout(status_group)
        status_group.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                padding: 10px;
                border-radius: 5px;
            }
        """)
        
        # Session info
        self.label_session = QLabel("📁 Session: No active session")
        self.label_session.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2196F3;
            padding: 5px;
        """)
        status_layout.addWidget(self.label_session)
        
        status_layout.addStretch()
        
        # Recording status
        self.label_status = QLabel("⏸️  Status: Idle")
        self.label_status.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #4CAF50;
            padding: 5px;
        """)
        status_layout.addWidget(self.label_status)
        
        status_layout.addStretch()
        
        # Data size
        self.label_datasize = QLabel("💾 Data: 0 GB")
        self.label_datasize.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #FF9800;
            padding: 5px;
        """)
        status_layout.addWidget(self.label_datasize)
        
        layout.addWidget(status_group)
        
        # Progress section
        progress_layout = QHBoxLayout()
        
        storage_label = QLabel("📊 Storage:")
        storage_label.setStyleSheet("color: #fff; font-weight: bold;")
        progress_layout.addWidget(storage_label)
        
        self.progress_storage = QProgressBar()
        self.progress_storage.setValue(35)
        self.progress_storage.setMaximumHeight(25)
        progress_layout.addWidget(self.progress_storage)
        
        upload_label = QLabel("☁️  Upload:")
        upload_label.setStyleSheet("color: #fff; font-weight: bold; margin-left: 20px;")
        progress_layout.addWidget(upload_label)
        
        self.progress_upload = QProgressBar()
        self.progress_upload.setValue(67)
        self.progress_upload.setMaximumHeight(25)
        progress_layout.addWidget(self.progress_upload)
        
        layout.addLayout(progress_layout)
        
        # Info text with styling
        info_label = QLabel("📈 System Overview:")
        info_label.setStyleSheet("color: #fff; font-weight: bold; font-size: 12px;")
        layout.addWidget(info_label)
        
        self.text_info = QTextEdit()
        self.text_info.setReadOnly(True)
        self.text_info.setMaximumHeight(180)
        self.text_info.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                font-family: 'Courier New', monospace;
                font-size: 11px;
                border: 2px solid #444;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        self.text_info.setPlainText("""
╔══════════════════════════════════════════════════════════════╗
║                   RECORDING SESSION INFO                     ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Sessions: 3 active      Topics: 8              Buffers: 95% ║
║  Recording: Idle         Alerts: 12 active                   ║
║  Data Size: 0.00 GB      Upload Rate: 45.2 Mbps              ║
║  Compression: 2.15x      Network: Connected                  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """)
        layout.addWidget(self.text_info)
        
        layout.addStretch()
        
        return widget
    
    def _create_sessions_tab(self):
        """Create sessions tab"""
        
        widget = QWidget()
        widget.setStyleSheet("background-color: #2b2b2b; color: #ffffff;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)
        
        # Header
        header = QLabel("📁 Recording Sessions")
        header.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold;
            color: #2196F3;
            padding: 10px;
            background-color: #1e1e1e;
            border-radius: 4px;
        """)
        layout.addWidget(header)
        
        # Sessions table
        self.table_sessions = QTableWidget()
        self.table_sessions.setColumnCount(6)
        self.table_sessions.setHorizontalHeaderLabels(["Session ID", "Status", "Duration", "Topics", "Data Size", "Uploaded"])
        self.table_sessions.setColumnWidth(0, 150)
        self.table_sessions.setColumnWidth(1, 100)
        self.table_sessions.setColumnWidth(2, 100)
        self.table_sessions.setColumnWidth(3, 80)
        self.table_sessions.setColumnWidth(4, 120)
        self.table_sessions.setColumnWidth(5, 120)
        self.table_sessions.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                gridline-color: #444;
            }
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #2196F3;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #0d47a1;
                color: #ffffff;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        self.table_sessions.itemSelectionChanged.connect(self._on_session_selected)
        layout.addWidget(self.table_sessions)
        
        return widget
    
    def _create_metrics_tab(self):
        """Create metrics tab with detailed data and graphs"""
        
        widget = QWidget()
        widget.setStyleSheet("background-color: #2b2b2b; color: #ffffff;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)
        
        # Header
        header = QLabel("📈 System Metrics & Performance Graphs")
        header.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold;
            color: #FF9800;
            padding: 10px;
            background-color: #1e1e1e;
            border-radius: 4px;
        """)
        layout.addWidget(header)
        
        # Create chart for metrics
        chart = self._create_metrics_chart()
        layout.addWidget(chart, 2)  # Take 2/3 of space
        
        # Metrics table
        self.table_metrics = QTableWidget()
        self.table_metrics.setColumnCount(3)
        self.table_metrics.setHorizontalHeaderLabels(["Metric", "Current", "Average"])
        self.table_metrics.setColumnWidth(0, 200)
        self.table_metrics.setColumnWidth(1, 150)
        self.table_metrics.setColumnWidth(2, 150)
        self.table_metrics.setMaximumHeight(200)
        self.table_metrics.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                gridline-color: #444;
            }
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #FF9800;
                color: #000000;
            }
            QHeaderView::section {
                background-color: #E65100;
                color: #ffffff;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table_metrics, 1)  # Take 1/3 of space
        
        return widget
    
    def _create_metrics_chart(self):
        """Create a chart showing metrics over time"""
        if not CHARTS_AVAILABLE:
            # Fallback if PyQtChart not available
            fallback = QLabel("📊 Charts require PyQtChart\nShowing metrics in table format below")
            fallback.setStyleSheet("""
                padding: 20px;
                background-color: #1e1e1e;
                color: #00ff00;
                border: 1px solid #444;
                border-radius: 4px;
                font-size: 12px;
            """)
            fallback.setAlignment(Qt.AlignCenter)
            return fallback
        
        try:
            chart = QChart()
            chart.setTitle("📊 Real-Time Metrics")
            chart.setBackgroundBrush(QColor("#1e1e1e"))
            chart.setTitleBrush(QColor("#FF9800"))
            
            # Create series for different metrics
            series_throughput = QLineSeries()
            series_throughput.setName("Data Rate (MB/s)")
            series_messages = QLineSeries()
            series_messages.setName("Message Rate (Hz)")
            
            # Add mock data points
            for i in range(1, 11):
                # Simulated data
                throughput = 5 + random.random() * 3
                messages = 100 + random.random() * 50
                series_throughput.append(i, throughput)
                series_messages.append(i, messages)
            
            chart.addSeries(series_throughput)
            chart.addSeries(series_messages)
            
            # Create axes
            axis_x = QValueAxis()
            axis_x.setLabelsColor(QColor("#ffffff"))
            axis_x.setTitleText("Time (s)")
            axis_x.setTitleBrush(QColor("#00ff00"))
            axis_x.setRange(0, 11)
            
            axis_y = QValueAxis()
            axis_y.setLabelsColor(QColor("#ffffff"))
            axis_y.setTitleText("Values")
            axis_y.setTitleBrush(QColor("#00ff00"))
            axis_y.setRange(0, 200)
            
            chart.addAxis(axis_x, Qt.AlignBottom)
            chart.addAxis(axis_y, Qt.AlignLeft)
            series_throughput.attachAxis(axis_x)
            series_throughput.attachAxis(axis_y)
            series_messages.attachAxis(axis_x)
            series_messages.attachAxis(axis_y)
            
            chart.legend().setVisible(True)
            chart.legend().setLabelColor(QColor("#ffffff"))
            
            # Create chart view
            chart_view = QChartView(chart)
            chart_view.setRenderHint(chart_view.Antialiasing)
            chart_view.setStyleSheet("background-color: #1e1e1e; border: 1px solid #444;")
            
            return chart_view
        except Exception as e:
            # Fallback on error
            fallback = QLabel(f"📊 Chart display error\nShowing metrics in table format")
            fallback.setStyleSheet("""
                padding: 20px;
                background-color: #1e1e1e;
                color: #00ff00;
                border: 1px solid #444;
                border-radius: 4px;
                font-size: 12px;
            """)
            fallback.setAlignment(Qt.AlignCenter)
            return fallback
    
    def _create_alerts_tab(self):
        """Create alerts tab"""
        
        widget = QWidget()
        widget.setStyleSheet("background-color: #2b2b2b; color: #ffffff;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)
        
        # Header
        header = QLabel("⚠️ System Alerts")
        header.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold;
            color: #f44336;
            padding: 10px;
            background-color: #1e1e1e;
            border-radius: 4px;
        """)
        layout.addWidget(header)
        
        # Alerts table
        self.table_alerts = QTableWidget()
        self.table_alerts.setColumnCount(4)
        self.table_alerts.setHorizontalHeaderLabels(["Time", "Level", "Message", "Details"])
        self.table_alerts.setColumnWidth(0, 120)
        self.table_alerts.setColumnWidth(1, 80)
        self.table_alerts.setColumnWidth(2, 300)
        self.table_alerts.setColumnWidth(3, 300)
        self.table_alerts.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                gridline-color: #444;
            }
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #f44336;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #c62828;
                color: #ffffff;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table_alerts)
        
        return widget
    
    def _create_logs_tab(self):
        """Create logs tab"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Logs text
        self.text_logs = QTextEdit()
        self.text_logs.setReadOnly(True)
        self.text_logs.setStyleSheet("background-color: #1e1e1e; color: #00ff00; font-family: monospace; font-size: 10px;")
        
        layout.addWidget(self.text_logs)
        
        return widget
    
    def _create_topics_tab(self):
        """Create topics tab"""
        
        widget = QWidget()
        widget.setStyleSheet("background-color: #2b2b2b; color: #ffffff;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)
        
        # Header
        header = QLabel("📡 ROS2 Topics")
        header.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold;
            color: #9C27B0;
            padding: 10px;
            background-color: #1e1e1e;
            border-radius: 4px;
        """)
        layout.addWidget(header)
        
        # Topics table
        self.table_topics = QTableWidget()
        self.table_topics.setColumnCount(5)
        self.table_topics.setHorizontalHeaderLabels(["Topic Name", "Type", "Messages/s", "Data Rate (KB/s)", "Status"])
        self.table_topics.setColumnWidth(0, 200)
        self.table_topics.setColumnWidth(1, 150)
        self.table_topics.setColumnWidth(2, 120)
        self.table_topics.setColumnWidth(3, 150)
        self.table_topics.setColumnWidth(4, 100)
        self.table_topics.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                gridline-color: #444;
            }
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #9C27B0;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #6A1B9A;
                color: #ffffff;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table_topics)
        
        return widget
    
    def _setup_toolbar(self):
        """Setup toolbar with all buttons"""
        
        toolbar = self.addToolBar("Main Controls")
        toolbar.setIconSize(QSize(16, 16))
        toolbar.setMovable(False)
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #1e1e1e;
                border: 1px solid #444;
                spacing: 5px;
                padding: 5px;
            }
            QToolButton {
                color: #ffffff;
                background-color: #2b2b2b;
                border: 1px solid #444;
                border-radius: 3px;
                padding: 5px;
                margin: 2px;
            }
            QToolButton:hover {
                background-color: #3a3a3a;
                border: 1px solid #555;
            }
            QToolButton:pressed {
                background-color: #2196F3;
                color: #ffffff;
            }
        """)
        
        # Recording controls
        self.btn_start = toolbar.addAction("▶️ Start Recording")
        self.btn_start.triggered.connect(self._on_start_recording)
        
        self.btn_pause = toolbar.addAction("⏸️  Pause")
        self.btn_pause.triggered.connect(self._on_pause_recording)
        
        self.btn_stop = toolbar.addAction("⏹️  Stop")
        self.btn_stop.triggered.connect(self._on_stop_recording)
        
        toolbar.addSeparator()
        
        # Session controls
        self.btn_new_session = toolbar.addAction("➕ New Session")
        self.btn_new_session.triggered.connect(self._on_new_session)
        
        self.btn_open_session = toolbar.addAction("📂 Open Session")
        self.btn_open_session.triggered.connect(self._on_open_session)
        
        toolbar.addSeparator()
        
        # Sync
        self.btn_sync = toolbar.addAction("☁️  Sync to Cloud")
        self.btn_sync.triggered.connect(self._on_sync)
        
        self.btn_export = toolbar.addAction("💾 Export Data")
        self.btn_export.triggered.connect(self._on_export)
        
        toolbar.addSeparator()
        
        # Refresh
        self.btn_refresh = toolbar.addAction("🔄 Refresh")
        self.btn_refresh.triggered.connect(self._on_refresh)
        
        # Settings
        self.btn_settings = toolbar.addAction("⚙️  Settings")
        self.btn_settings.triggered.connect(self._on_settings)
    
    def _setup_docks(self):
        """Setup dock widgets"""
        
        # Status dock
        dock = QDockWidget("System Status", self)
        dock.setStyleSheet("""
            QDockWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #444;
            }
            QDockWidget::title {
                background-color: #1e1e1e;
                color: #2196F3;
                padding: 5px;
                font-weight: bold;
            }
        """)
        self.text_system = QTextEdit()
        self.text_system.setReadOnly(True)
        self.text_system.setMaximumHeight(150)
        self.text_system.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                border: none;
                font-family: 'Courier New', monospace;
                font-size: 9px;
                padding: 5px;
            }
        """)
        dock.setWidget(self.text_system)
        self.addDockWidget(Qt.BottomDockWidgetArea, dock)
    
    def _load_initial_data(self):
        """Load and display initial data"""
        
        logger.info("Loading initial demo data...")
        
        # Load sessions
        sessions = self.mock_api.get_sessions()
        self._update_sessions_table(sessions)
        
        # Load alerts
        alerts = self.mock_api.get_alerts()
        self._update_alerts_table(alerts)
        
        # Load logs
        logs = self.mock_api.get_logs()
        self._update_logs_table(logs)
        
        # Load topics
        topics = self.mock_api.get_topics()
        self._update_topics_table(topics)
        
        # Load metrics
        metrics = self.mock_api.get_metrics()
        self._update_metrics_table(metrics)
        
        logger.info(f"Loaded: {len(sessions)} sessions, {len(alerts)} alerts, {len(logs)} logs, {len(topics)} topics")
    
    def _update_sessions_table(self, sessions):
        """Update sessions table"""
        self.table_sessions.setRowCount(len(sessions))
        
        for row, session in enumerate(sessions):
            self.table_sessions.setItem(row, 0, QTableWidgetItem(session['session_id']))
            self.table_sessions.setItem(row, 1, QTableWidgetItem(session['status']))
            self.table_sessions.setItem(row, 2, QTableWidgetItem(f"{session['duration_seconds']}s"))
            self.table_sessions.setItem(row, 3, QTableWidgetItem(str(session['topics_count'])))
            self.table_sessions.setItem(row, 4, QTableWidgetItem(f"{session['data_size_bytes'] / 1e9:.2f} GB"))
            self.table_sessions.setItem(row, 5, QTableWidgetItem(f"{session['uploaded_bytes'] / 1e9:.2f} GB"))
    
    def _update_alerts_table(self, alerts):
        """Update alerts table"""
        self.table_alerts.setRowCount(len(alerts))
        
        for row, alert in enumerate(alerts):
            self.table_alerts.setItem(row, 0, QTableWidgetItem(alert.get('timestamp', '')[:16]))
            
            level_item = QTableWidgetItem(alert.get('level', 'INFO'))
            if alert.get('level') == 'ERROR':
                level_item.setForeground(QColor('#FF5252'))
            elif alert.get('level') == 'WARNING':
                level_item.setForeground(QColor('#FFC107'))
            else:
                level_item.setForeground(QColor('#4CAF50'))
            self.table_alerts.setItem(row, 1, level_item)
            
            self.table_alerts.setItem(row, 2, QTableWidgetItem(alert.get('message', '')))
            self.table_alerts.setItem(row, 3, QTableWidgetItem(alert.get('details', '')))
    
    def _update_logs_table(self, logs):
        """Update logs display"""
        log_text = ""
        for log in logs[:50]:  # Show last 50 logs
            timestamp = log.get('timestamp', '')[:19]
            message = log.get('message', '')
            log_text += f"[{timestamp}] {message}\n"
        
        self.text_logs.setPlainText(log_text)
    
    def _update_topics_table(self, topics):
        """Update topics table"""
        self.table_topics.setRowCount(len(topics))
        
        for row, topic in enumerate(topics):
            self.table_topics.setItem(row, 0, QTableWidgetItem(topic['name']))
            self.table_topics.setItem(row, 1, QTableWidgetItem(topic['type']))
            self.table_topics.setItem(row, 2, QTableWidgetItem(f"{topic['message_rate']:.1f}"))
            self.table_topics.setItem(row, 3, QTableWidgetItem(f"{topic['data_rate']:.2f}"))
            self.table_topics.setItem(row, 4, QTableWidgetItem(topic['status']))
    
    def _update_metrics_table(self, metrics):
        """Update metrics table"""
        # Extract current values (last item in history)
        data_rate = metrics['throughput'][-1] if metrics.get('throughput') else 0
        message_rate = metrics['message_rate'][-1] if metrics.get('message_rate') else 0
        buffer_occ = metrics['buffer_occupancy'][-1] if metrics.get('buffer_occupancy') else 0
        upload_speed = metrics['upload_speed'][-1] if metrics.get('upload_speed') else 0
        
        # Calculate averages
        data_rate_avg = sum(metrics.get('throughput', [0])) / max(len(metrics.get('throughput', [1])), 1)
        message_rate_avg = sum(metrics.get('message_rate', [0])) / max(len(metrics.get('message_rate', [1])), 1)
        buffer_avg = sum(metrics.get('buffer_occupancy', [0])) / max(len(metrics.get('buffer_occupancy', [1])), 1)
        upload_avg = sum(metrics.get('upload_speed', [0])) / max(len(metrics.get('upload_speed', [1])), 1)
        
        metric_rows = [
            ("Data Transfer Rate (MB/s)", f"{data_rate:.2f}", f"{data_rate_avg:.2f}"),
            ("Message Rate (Hz)", f"{message_rate:.1f}", f"{message_rate_avg:.1f}"),
            ("Buffer Occupancy (%)", f"{buffer_occ:.1f}", f"{buffer_avg:.1f}"),
            ("Upload Speed (Mbps)", f"{upload_speed:.2f}", f"{upload_avg:.2f}"),
            ("CPU Usage (%)", f"{random.uniform(20, 60):.1f}", f"{random.uniform(25, 55):.1f}"),
            ("Memory Usage (MB)", f"{random.uniform(500, 2000):.1f}", f"{random.uniform(600, 1800):.1f}"),
        ]
        
        self.table_metrics.setRowCount(len(metric_rows))
        for row, (name, current, avg) in enumerate(metric_rows):
            self.table_metrics.setItem(row, 0, QTableWidgetItem(name))
            self.table_metrics.setItem(row, 1, QTableWidgetItem(current))
            self.table_metrics.setItem(row, 2, QTableWidgetItem(avg))
    
    def _on_data_updated(self, data):
        """Called when data is updated"""
        try:
            if data.get('alerts'):
                self._update_alerts_table(data['alerts'])
            if data.get('logs'):
                self._update_logs_table(data['logs'])
            if data.get('sessions'):
                self._update_sessions_table(data['sessions'])
        except Exception as e:
            logger.error(f"Error updating display: {e}")
    
    def _periodic_update(self):
        """Periodic UI update"""
        try:
            metrics = self.mock_api.get_metrics()
            
            # Update status
            status_text = "Recording" if self.is_recording else "Idle"
            status_color = "#4CAF50" if self.is_recording else "#666666"
            self.label_status.setText(f"Status: {status_text}")
            self.label_status.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {status_color};")
            
            # Update data size
            sessions = self.mock_api.get_sessions()
            total_size = sum(s.get('data_size_bytes', 0) for s in sessions) / 1e9
            self.label_datasize.setText(f"Data: {total_size:.2f} GB")
            
            # Update progress bars
            self.progress_storage.setValue(random.randint(30, 70))
            self.progress_upload.setValue(random.randint(50, 95))
            
            # Extract current metrics
            data_rate = metrics['throughput'][-1] if metrics.get('throughput') else 0
            message_rate = metrics['message_rate'][-1] if metrics.get('message_rate') else 0
            buffer_occ = metrics['buffer_occupancy'][-1] if metrics.get('buffer_occupancy') else 0
            
            # Update system status
            status_text = f"""
System Status: {datetime.now().strftime('%H:%M:%S')}
─────────────────────────────
CPU: {random.uniform(20, 60):.1f}%
Memory: {random.uniform(500, 2000):.1f} MB
Disk I/O: {data_rate:.2f} MB/s
Data Rate: {data_rate:.2f} MB/s
Message Rate: {message_rate:.1f} Hz
Buffer: {buffer_occ:.1f}%
            """
            self.text_system.setPlainText(status_text)
            
            # Update metrics table
            self._update_metrics_table(metrics)
            
        except Exception as e:
            logger.error(f"Periodic update error: {e}")
    
    def _on_session_selected(self):
        """Handle session selection"""
        rows = self.table_sessions.selectedIndexes()
        if rows:
            row = rows[0].row()
            session_id = self.table_sessions.item(row, 0).text()
            self.current_session = session_id
            self.label_session.setText(f"Session: {session_id}")
            logger.info(f"Selected session: {session_id}")
    
    # Button callbacks
    def _on_start_recording(self):
        """Start recording button clicked with visual feedback"""
        self.is_recording = True
        
        # Update status bar
        self.statusBar().showMessage("🎯 Recording started - capturing ROS2 topics...", 5000)
        
        # Show notification
        msg = QMessageBox(self)
        msg.setWindowTitle("✅ Recording Started")
        msg.setText("🎯 Live Recording Active\n\n" +
                   "Status: Recording ROS2 topics in real-time\n" +
                   "Mode: Live data capture\n" +
                   "Data Rate: Monitoring...\n\n" +
                   "The demo is simulating live data recording from multiple ROS2 topics.")
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #4CAF50;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        msg.exec_()
        logger.info("Recording started - status updated in UI")
    
    def _on_pause_recording(self):
        """Pause recording button clicked"""
        self.is_recording = False
        self.statusBar().showMessage("⏸️  Recording paused", 5000)
        
        msg = QMessageBox(self)
        msg.setWindowTitle("⏸️  Recording Paused")
        msg.setText("Recording Paused\n\n" +
                   "Data capture is temporarily suspended.\n" +
                   "Click 'Start Recording' to resume.")
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #FF9800;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
            }
        """)
        msg.exec_()
        logger.info("Recording paused")
    
    def _on_stop_recording(self):
        """Stop recording button clicked"""
        self.is_recording = False
        self.statusBar().showMessage("⏹️  Recording stopped - data saved", 5000)
        
        # Show comprehensive stop dialog
        msg = QMessageBox(self)
        msg.setWindowTitle("✅ Recording Stopped")
        msg.setText("Recording Session Completed\n\n" +
                   "Status: ✅ Successfully stopped\n" +
                   "Data Saved: Yes\n" +
                   "Compression: 2.15x (zstandard level 10)\n" +
                   "Encryption: AES-256-GCM\n" +
                   "Upload Status: Ready for sync\n\n" +
                   "Data is now available for cloud sync or export.")
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
            }
        """)
        msg.exec_()
        logger.info("Recording stopped - data saved and ready for upload")
    
    def _on_new_session(self):
        """Create new session with dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("📁 Create New Recording Session")
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QLineEdit, QSpinBox, QComboBox {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                padding: 5px;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 7px 20px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #0d47a1;
            }
        """)
        
        layout = QFormLayout()
        
        from PyQt5.QtWidgets import QLineEdit
        session_name = QLineEdit()
        session_name.setText(f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        layout.addRow("Session Name:", session_name)
        
        description = QLineEdit()
        description.setText("Demo recording session")
        layout.addRow("Description:", description)
        
        # Buttons
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("✅ Create Session")
        cancel_btn = QPushButton("❌ Cancel")
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow(button_layout)
        
        dialog.setLayout(layout)
        
        self.current_session = session_name.text()
        
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        
        if dialog.exec_():
            self.statusBar().showMessage(f"✅ New session created: {self.current_session}", 5000)
            msg = QMessageBox(self)
            msg.setWindowTitle("✅ Session Created")
            msg.setText(f"Recording Session Created\n\n" +
                       f"Session Name: {session_name.text()}\n" +
                       f"Description: {description.text()}\n" +
                       f"Status: Ready to record\n\n" +
                       f"Click 'Start Recording' to begin capturing data.")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #2b2b2b;
                }
                QMessageBox QLabel {
                    color: #ffffff;
                }
                QPushButton {
                    background-color: #4CAF50;
                    color: #ffffff;
                    border: none;
                    padding: 5px 15px;
                    border-radius: 3px;
                }
            """)
            msg.exec_()
            logger.info(f"New session created: {self.current_session}")
    
    def _on_open_session(self):
        """Open session"""
        if self.current_session:
            self.statusBar().showMessage(f"📂 Opened session: {self.current_session}", 5000)
            msg = QMessageBox(self)
            msg.setWindowTitle("📂 Session Opened")
            msg.setText(f"Session: {self.current_session}\n\n" +
                       "Session loaded successfully.\n" +
                       "All data is now visible in the dashboard.")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #2b2b2b;
                }
                QMessageBox QLabel {
                    color: #ffffff;
                }
                QPushButton {
                    background-color: #2196F3;
                    color: #ffffff;
                    border: none;
                    padding: 5px 15px;
                    border-radius: 3px;
                }
            """)
            msg.exec_()
            logger.info(f"Opened session: {self.current_session}")
        else:
            msg = QMessageBox.warning(self, "⚠️  No Session", "Please select or create a session first")
    
    def _on_sync(self):
        """Sync to cloud with progress"""
        self.statusBar().showMessage("☁️  Syncing data to cloud...", 5000)
        
        msg = QMessageBox(self)
        msg.setWindowTitle("☁️  Cloud Sync")
        msg.setText("Cloud Data Synchronization\n\n" +
                   "Status: Uploading data to cloud storage\n" +
                   "Protocol: HTTPS with encryption\n" +
                   "Compression: Enabled (zstandard)\n" +
                   "Estimated Time: 2-5 minutes\n\n" +
                   "✅ Mock upload completing in demo mode\n" +
                   "Your data is being synchronized securely.")
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
            }
        """)
        msg.exec_()
        logger.info("Cloud sync initiated")
    
    def _on_export(self):
        """Export data with format selection"""
        self.statusBar().showMessage("💾 Exporting data...", 5000)
        
        dialog = QDialog(self)
        dialog.setWindowTitle("💾 Export Data")
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QCheckBox {
                color: #ffffff;
            }
            QCheckBox::indicator {
                background-color: #1e1e1e;
                border: 1px solid #444;
            }
            QCheckBox::indicator:checked {
                background-color: #2196F3;
            }
            QPushButton {
                background-color: #FF9800;
                color: #ffffff;
                border: none;
                padding: 7px 20px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #E65100;
            }
        """)
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Select export format(s):"))
        
        cb_hdf5 = QCheckBox("📊 HDF5 (Hierarchical Data Format)")
        cb_hdf5.setChecked(True)
        cb_parquet = QCheckBox("📈 Parquet (Columnar Format)")
        cb_parquet.setChecked(True)
        cb_rosbag = QCheckBox("🎯 ROS Bag 2 (Native ROS2 Format)")
        cb_rosbag.setChecked(True)
        cb_csv = QCheckBox("📄 CSV (Spreadsheet Format)")
        
        layout.addWidget(cb_hdf5)
        layout.addWidget(cb_parquet)
        layout.addWidget(cb_rosbag)
        layout.addWidget(cb_csv)
        
        button_layout = QHBoxLayout()
        export_btn = QPushButton("✅ Export")
        cancel_btn = QPushButton("❌ Cancel")
        button_layout.addWidget(export_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        export_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        
        if dialog.exec_():
            formats = []
            if cb_hdf5.isChecked(): formats.append("HDF5")
            if cb_parquet.isChecked(): formats.append("Parquet")
            if cb_rosbag.isChecked(): formats.append("ROS Bag 2")
            if cb_csv.isChecked(): formats.append("CSV")
            
            self.statusBar().showMessage(f"✅ Data exported in {', '.join(formats)}", 5000)
            
            msg = QMessageBox(self)
            msg.setWindowTitle("✅ Export Complete")
            msg.setText("Data Export Successfully Completed\n\n" +
                       f"Formats: {', '.join(formats)}\n" +
                       f"Status: ✅ Ready for download\n" +
                       f"Location: /exports/data/\n\n" +
                       f"Your data is ready for machine learning pipelines.")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #2b2b2b;
                }
                QMessageBox QLabel {
                    color: #ffffff;
                }
                QPushButton {
                    background-color: #4CAF50;
                    color: #ffffff;
                    border: none;
                    padding: 5px 15px;
                    border-radius: 3px;
                }
            """)
            msg.exec_()
            logger.info(f"Data exported in formats: {', '.join(formats)}")
    
    def _on_refresh(self):
        """Refresh all data with visual feedback"""
        self.statusBar().showMessage("🔄 Refreshing all data...", 3000)
        self._load_initial_data()
        self.statusBar().showMessage("✅ All data refreshed!", 5000)
        
        msg = QMessageBox(self)
        msg.setWindowTitle("🔄 Data Refreshed")
        msg.setText("Dashboard Data Refresh Complete\n\n" +
                   "✅ Sessions updated\n" +
                   "✅ Metrics refreshed\n" +
                   "✅ Alerts retrieved\n" +
                   "✅ Logs synchronized\n" +
                   "✅ Topics scanned\n\n" +
                   "All data is current.")
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #2b2b2b;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
            }
        """)
        msg.exec_()
        logger.info("Data refreshed")
    
    def _on_settings(self):
        """Open settings dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("⚙️  Dashboard Settings")
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QLineEdit, QSpinBox, QComboBox {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444;
                padding: 5px;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                padding: 7px 20px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #0d47a1;
            }
        """)
        
        layout = QFormLayout()
        
        # Theme selector
        theme_combo = QComboBox()
        theme_combo.addItems(["Dark (Default)", "Light", "Solarized", "High Contrast"])
        theme_combo.setCurrentIndex(0)
        layout.addRow("Theme:", theme_combo)
        
        # Update interval
        from PyQt5.QtWidgets import QSpinBox
        interval_spin = QSpinBox()
        interval_spin.setMinimum(100)
        interval_spin.setMaximum(5000)
        interval_spin.setValue(500)
        interval_spin.setSuffix(" ms")
        layout.addRow("Update Interval:", interval_spin)
        
        # Compression level
        compression_spin = QSpinBox()
        compression_spin.setMinimum(1)
        compression_spin.setMaximum(22)
        compression_spin.setValue(10)
        layout.addRow("Compression Level (zstandard):", compression_spin)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("✅ Save Settings")
        cancel_btn = QPushButton("❌ Cancel")
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow(button_layout)
        
        dialog.setLayout(layout)
        
        save_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        
        if dialog.exec_():
            self.statusBar().showMessage("⚙️  Settings saved successfully", 5000)
            logger.info("Settings updated")
    
    
    def closeEvent(self, event):
        """Handle window close"""
        logger.info("Closing demo dashboard...")
        self.worker.stop()
        self.update_timer.stop()
        event.accept()


def main():
    """Launch enhanced demo dashboard"""
    
    logger.info("=" * 80)
    logger.info("🎭 ENHANCED PyQt5 Recording Dashboard - FULL DEMO MODE")
    logger.info("=" * 80)
    logger.info("With complete data visualization, working buttons, and real-time updates")
    logger.info("=" * 80)
    
    app = QApplication(sys.argv)
    app.setApplicationName("ROS2 Recording Dashboard - ENHANCED DEMO")
    app.setApplicationVersion("2.0.0-DEMO")
    
    # Apply theme
    theme_manager = ThemeManager()
    theme_manager.apply_theme(app, "dark")
    
    try:
        window = EnhancedDemoMainWindow()
        window.show()
        logger.info("✅ Demo dashboard launched successfully")
    except Exception as e:
        logger.error(f"❌ Failed to launch demo: {e}", exc_info=True)
        print(f"Error: {e}")
        return 1
    
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
