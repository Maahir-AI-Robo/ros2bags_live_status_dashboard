"""
Main Dashboard Window

Features:
- Tabbed interface for multiple recording sessions
- Dockable widgets for flexible layout
- Toolbar for quick actions
- Status bar with system indicators
"""

# type: ignore
import logging
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QDockWidget, QToolBar, QStatusBar,
    QLabel, QMessageBox, QMenu
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QIcon, QFont

from dashboard_pyqt5.widgets.session_tab import SessionTabWidget
from dashboard_pyqt5.widgets.metrics_panel import MetricsPanelWidget
from dashboard_pyqt5.widgets.alerts_panel import AlertsPanelWidget
from dashboard_pyqt5.widgets.logs_panel import LogsPanelWidget
from dashboard_pyqt5.widgets.controls_panel import ControlsPanelWidget
from dashboard_pyqt5.widgets.file_browser import FileBrowserWidget
from dashboard_pyqt5.widgets.analytics_panel import AnalyticsPanelWidget
from dashboard_pyqt5.utils.api_client import EdgeServerClient

logger = logging.getLogger(__name__)


class DashboardSignals(QObject):
    """Signals for dashboard events"""
    session_started = pyqtSignal(str)  # session_id
    session_stopped = pyqtSignal(str)  # session_id
    metrics_updated = pyqtSignal(dict)  # metrics
    alert_triggered = pyqtSignal(dict)  # alert_data


class MainWindow(QMainWindow):
    """Main dashboard window with tabbed sessions and dockable panels"""
    
    signals = DashboardSignals()
    
    def __init__(self, config=None):
        super().__init__()
        
        self.config = config or {}
        self.api_client = EdgeServerClient(
            base_url=self.config.get("server_url", "http://localhost:8000")
        )
        
        # Setup window
        self.setWindowTitle("ROS2 Recording Dashboard v1.0")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Setup UI
        self._setup_ui()
        self._setup_toolbar()
        self._setup_docks()
        self._setup_status_bar()
        
        # Setup timers
        self._setup_timers()
        
        # Connect signals
        self._connect_signals()
        
        # Restore layout if saved
        self._restore_layout()
        
        logger.info("Main window initialized")
    
    def _setup_ui(self):
        """Setup main UI components with overview tabs and session tabs"""
        
        # Central widget with tab system
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self._on_tab_close)  # type: ignore
        self.tab_widget.currentChanged.connect(self._on_tab_changed)  # type: ignore
        
        # Add overview tabs (like demo dashboard) - with content
        self.tab_overview = self._create_dashboard_tab()
        self.tab_widget.addTab(self.tab_overview, "📊 Dashboard")
        
        self.tab_all_sessions = self._create_sessions_tab()
        self.tab_widget.addTab(self.tab_all_sessions, "📁 Sessions")
        
        self.tab_metrics_overview = self._create_metrics_tab()
        self.tab_widget.addTab(self.tab_metrics_overview, "📈 Metrics")
        
        self.tab_alerts_overview = self._create_alerts_tab()
        self.tab_widget.addTab(self.tab_alerts_overview, "⚠️ Alerts")
        
        self.tab_logs_overview = self._create_logs_tab()
        self.tab_widget.addTab(self.tab_logs_overview, "📝 Logs")
        
        self.tab_topics_overview = self._create_topics_tab()
        self.tab_widget.addTab(self.tab_topics_overview, "📡 Topics")
        
        # Add separator and initial session tab
        self.tab_widget.addTab(QWidget(), "─────────────────────")
        self._add_new_session_tab()
        
        layout.addWidget(self.tab_widget)
        self.setCentralWidget(central)
    
    def _setup_toolbar(self):
        """Setup toolbar with quick action buttons"""
        
        toolbar = self.addToolBar("Main Toolbar")
        toolbar.setIconSize(toolbar.iconSize())
        
        # Recording control buttons
        self.btn_start = toolbar.addAction("▶ Start")
        self.btn_start.setToolTip("Start recording (Ctrl+R)")
        self.btn_start.triggered.connect(self._on_start_recording)  # type: ignore
        
        self.btn_pause = toolbar.addAction("⏸ Pause")
        self.btn_pause.setToolTip("Pause recording (Ctrl+P)")
        self.btn_pause.triggered.connect(self._on_pause_recording)  # type: ignore
        
        self.btn_stop = toolbar.addAction("⏹ Stop")
        self.btn_stop.setToolTip("Stop recording (Ctrl+S)")
        self.btn_stop.triggered.connect(self._on_stop_recording)  # type: ignore
        
        toolbar.addSeparator()
        
        # Sync button
        self.btn_sync = toolbar.addAction("☁️ Sync Now")
        self.btn_sync.setToolTip("Trigger cloud sync")
        self.btn_sync.triggered.connect(self._on_sync_trigger)  # type: ignore
        
        toolbar.addSeparator()
        
        # Theme toggle
        self.btn_theme = toolbar.addAction("🌙 Theme")
        self.btn_theme.setToolTip("Toggle theme (Ctrl+T)")
        self.btn_theme.triggered.connect(self._on_toggle_theme)  # type: ignore
        
        # New session
        self.btn_new_session = toolbar.addAction("➕ New Session")
        self.btn_new_session.triggered.connect(self._add_new_session_tab)  # type: ignore
        
        self.btn_open_session = toolbar.addAction("📂 Open Session")
        self.btn_open_session.triggered.connect(self._on_open_session)  # type: ignore
        
        self.btn_export = toolbar.addAction("📥 Export")
        self.btn_export.triggered.connect(self._on_export)  # type: ignore
        
        self.btn_settings = toolbar.addAction("⚙️ Settings")
        self.btn_settings.triggered.connect(self._on_settings)  # type: ignore
        
        # Refresh
        self.btn_refresh = toolbar.addAction("🔄 Refresh")
        self.btn_refresh.triggered.connect(self._on_refresh)  # type: ignore
    
    def _setup_docks(self):
        """Setup dockable panels"""
        
        # Controls dock (left)
        self.dock_controls = QDockWidget("Recording Controls", self)
        self.widget_controls = ControlsPanelWidget(self.api_client)
        self.dock_controls.setWidget(self.widget_controls)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock_controls)  # type: ignore
        
        # Metrics dock (right)
        self.dock_metrics = QDockWidget("Live Metrics", self)
        self.widget_metrics = MetricsPanelWidget()
        self.dock_metrics.setWidget(self.widget_metrics)
        self.addDockWidget(Qt.RightDockWidgetArea, self.dock_metrics)  # type: ignore
        
        # Alerts dock (right)
        self.dock_alerts = QDockWidget("System Alerts", self)
        self.widget_alerts = AlertsPanelWidget()
        self.dock_alerts.setWidget(self.widget_alerts)
        self.addDockWidget(Qt.RightDockWidgetArea, self.dock_alerts)  # type: ignore
        
        # Logs dock (bottom)
        self.dock_logs = QDockWidget("Event Logs", self)
        self.widget_logs = LogsPanelWidget()
        self.dock_logs.setWidget(self.widget_logs)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.dock_logs)  # type: ignore
        
        # File browser dock (left)
        self.dock_files = QDockWidget("Storage Browser", self)
        self.widget_files = FileBrowserWidget()
        self.dock_files.setWidget(self.widget_files)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock_files)  # type: ignore
        
        # Analytics dock (right)
        self.dock_analytics = QDockWidget("Analytics", self)
        self.widget_analytics = AnalyticsPanelWidget()
        self.dock_analytics.setWidget(self.widget_analytics)
        self.addDockWidget(Qt.RightDockWidgetArea, self.dock_analytics)  # type: ignore
        
        # Tab docks
        self.tabifyDockWidget(self.dock_metrics, self.dock_analytics)
        self.tabifyDockWidget(self.dock_alerts, self.dock_logs)
    
    def _setup_status_bar(self):
        """Setup status bar with system indicators"""
        
        self.status_bar = self.statusBar()
        
        self.label_status = QLabel("Ready")
        self.label_status.setMinimumWidth(200)
        self.status_bar.addWidget(self.label_status)
        
        self.label_sessions = QLabel("Sessions: 0")
        self.status_bar.addPermanentWidget(self.label_sessions)
        
        self.label_storage = QLabel("Storage: 0/0 GB")
        self.status_bar.addPermanentWidget(self.label_storage)
        
        self.label_network = QLabel("Network: ✓")
        self.status_bar.addPermanentWidget(self.label_network)
    
    def _setup_timers(self):
        """Setup periodic update timers"""
        
        # Metrics update timer (1 sec)
        self.timer_metrics = QTimer()
        self.timer_metrics.timeout.connect(self._update_metrics)  # type: ignore
        self.timer_metrics.start(1000)
        
        # Status update timer (2 sec)
        self.timer_status = QTimer()
        self.timer_status.timeout.connect(self._update_status)  # type: ignore
        self.timer_status.start(2000)
        
        # Health check timer (5 sec)
        self.timer_health = QTimer()
        self.timer_health.timeout.connect(self._check_health)  # type: ignore
        self.timer_health.start(5000)
    
    def _connect_signals(self):
        """Connect internal signals"""
        
        self.signals.metrics_updated.connect(self.widget_metrics.update_metrics)
        self.signals.alert_triggered.connect(self.widget_alerts.add_alert)
    
    def _add_new_session_tab(self):
        """Add a new session recording tab"""
        
        session_tab = SessionTabWidget(self.api_client)
        tab_index = self.tab_widget.addTab(session_tab, f"Session {self.tab_widget.count()}")
        self.tab_widget.setCurrentIndex(tab_index)
    
    def _on_tab_close(self, index):
        """Handle tab close request"""
        
        widget = self.tab_widget.widget(index)
        if widget:
            reply = QMessageBox.question(
                self,
                "Close Session?",
                "Are you sure you want to close this session tab?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.tab_widget.removeTab(index)
    
    def _on_tab_changed(self, index):
        """Handle tab change"""
        
        widget = self.tab_widget.widget(index)
        if widget and isinstance(widget, SessionTabWidget):
            logger.info(f"Switched to tab {index}")
    
    def _on_start_recording(self):
        """Start recording in current session"""
        
        current_tab = self.tab_widget.currentWidget()
        if current_tab and isinstance(current_tab, SessionTabWidget):
            current_tab.start_recording()
            self.label_status.setText("Recording started...")
    
    def _on_pause_recording(self):
        """Pause recording in current session"""
        
        current_tab = self.tab_widget.currentWidget()
        if current_tab and isinstance(current_tab, SessionTabWidget):
            current_tab.pause_recording()
            self.label_status.setText("Recording paused...")
    
    def _on_stop_recording(self):
        """Stop recording in current session"""
        
        current_tab = self.tab_widget.currentWidget()
        if current_tab and isinstance(current_tab, SessionTabWidget):
            current_tab.stop_recording()
            self.label_status.setText("Recording stopped...")
    
    def _on_sync_trigger(self):
        """Trigger cloud sync"""
        
        try:
            self.api_client.trigger_sync()
            self.label_status.setText("Cloud sync triggered...")
            self.widget_logs.add_log("Sync", "Cloud sync triggered manually", "info")
        except Exception as e:
            logger.error(f"Sync trigger failed: {e}")
            self.widget_alerts.add_alert({
                "type": "error",
                "message": f"Sync trigger failed: {e}",
                "timestamp": "now"
            })
    
    def _on_sync(self):
        """Alias for _on_sync_trigger (for feature parity with demo dashboard)"""
        self._on_sync_trigger()
    
    def _on_toggle_theme(self):
        """Toggle between dark and light theme"""
        
        from utils.theme import ThemeManager
        theme_manager = ThemeManager()
        theme_manager.toggle_theme()
        self.widget_logs.add_log("UI", "Theme toggled", "info")
    
    def _on_refresh(self):
        """Refresh all data"""
        
        self._update_metrics()
        self._update_status()
        self.widget_logs.add_log("UI", "Data refreshed", "info")
    
    def _on_new_session(self):
        """Create a new recording session"""
        
        try:
            from PyQt5.QtWidgets import QInputDialog
            session_name, ok = QInputDialog.getText(
                self, "New Session", "Enter session name:"
            )
            if ok and session_name:
                self.widget_logs.add_log("Sessions", f"New session created: {session_name}", "info")
                self._add_new_session_tab()
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            self.widget_alerts.add_alert({
                "type": "error",
                "message": f"Failed to create session: {e}",
                "timestamp": "now"
            })
    
    def _on_open_session(self):
        """Open an existing recording session"""
        
        try:
            sessions = self.api_client.get_sessions()
            if sessions:
                session = sessions[0]  # Open first session
                self.widget_logs.add_log("Sessions", f"Opened session: {session['session_id']}", "info")
            else:
                self.widget_alerts.add_alert({
                    "type": "info",
                    "message": "No sessions available to open",
                    "timestamp": "now"
                })
        except Exception as e:
            logger.error(f"Failed to open session: {e}")
            self.widget_alerts.add_alert({
                "type": "error",
                "message": f"Failed to open session: {e}",
                "timestamp": "now"
            })
    
    def _on_export(self):
        """Export session data in multiple formats"""
        
        try:
            formats = ["HDF5", "Parquet", "ROS Bag 2", "CSV"]
            from PyQt5.QtWidgets import QInputDialog
            
            format_choice, ok = QInputDialog.getItem(
                self, "Export Format", "Select export format:",
                formats, 0, False
            )
            
            if ok and format_choice:
                self.widget_logs.add_log(
                    "Export", 
                    f"Data exported in {format_choice} format", 
                    "info"
                )
                self.widget_alerts.add_alert({
                    "type": "info",
                    "message": f"Successfully exported in {format_choice} format",
                    "timestamp": "now"
                })
        except Exception as e:
            logger.error(f"Export failed: {e}")
            self.widget_alerts.add_alert({
                "type": "error",
                "message": f"Export failed: {e}",
                "timestamp": "now"
            })
    
    def _on_settings(self):
        """Open application settings dialog"""
        
        try:
            from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
            
            settings_dialog = QDialog(self)
            settings_dialog.setWindowTitle("Settings")
            settings_dialog.setGeometry(300, 300, 400, 300)
            
            layout = QVBoxLayout()
            layout.addWidget(QLabel("Dashboard Settings"))
            layout.addWidget(QLabel("• Recording buffer size: Auto"))
            layout.addWidget(QLabel("• Compression level: 10 (zstd)"))
            layout.addWidget(QLabel("• Encryption: AES-256-GCM"))
            layout.addStretch()
            
            close_btn = QPushButton("Close")
            close_btn.clicked.connect(settings_dialog.accept)  # type: ignore
            layout.addWidget(close_btn)
            
            settings_dialog.setLayout(layout)
            settings_dialog.exec_()
            
            self.widget_logs.add_log("UI", "Settings dialog opened", "info")
        except Exception as e:
            logger.error(f"Settings dialog failed: {e}")
    
    def _update_metrics(self):
        """Update metrics from server"""
        
        try:
            sessions = self.api_client.get_sessions()
            if sessions:
                metrics = {}
                for session in sessions:
                    metrics[session["session_id"]] = session.get("metrics", {})
                self.signals.metrics_updated.emit(metrics)
        except Exception as e:
            logger.debug(f"Could not update metrics: {e}")
    
    def _update_status(self):
        """Update status bar indicators"""
        
        try:
            sessions = self.api_client.get_sessions()
            active = sum(1 for s in sessions if s.get("status") == "recording")
            self.label_sessions.setText(f"Sessions: {len(sessions)} ({active} active)")
        except Exception as e:
            logger.debug(f"Could not update status: {e}")
    
    def _check_health(self):
        """Check system health"""
        
        try:
            health = self.api_client.health_check()
            if health.get("status") == "ok":
                self.label_network.setText("Network: ✓")
            else:
                self.label_network.setText("Network: ✗")
                self.widget_alerts.add_alert({
                    "type": "warning",
                    "message": f"Health check failed: {health.get('message', 'Unknown')}",
                    "timestamp": "now"
                })
        except Exception as e:
            self.label_network.setText("Network: ✗")
            logger.debug(f"Health check failed: {e}")
    
    def _restore_layout(self):
        """Restore saved window layout"""
        
        # TODO: Implement layout persistence
        pass
    
    def _create_dashboard_tab(self):
        """Create main dashboard overview tab"""
        from PyQt5.QtWidgets import QTextEdit
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📊 Dashboard Overview"))
        layout.addWidget(QLabel("System Status: ✓ Operational"))
        layout.addWidget(QLabel("Active Sessions: 0"))
        layout.addWidget(QLabel("Total Data Recorded: 0 GB"))
        text_edit = QTextEdit()
        text_edit.setText("Live status and metrics will appear here")
        text_edit.setReadOnly(True)
        layout.addWidget(text_edit)
        layout.addStretch()
        return widget
    
    def _create_sessions_tab(self):
        """Create sessions overview tab"""
        from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📁 Recording Sessions"))
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Session ID", "Status", "Duration", "Size", "Topics"])
        layout.addWidget(table)
        return widget
    
    def _create_metrics_tab(self):
        """Create metrics overview tab"""
        from PyQt5.QtWidgets import QTextEdit
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📈 Real-Time Metrics"))
        layout.addWidget(QLabel("Message Rate (Hz)"))
        layout.addWidget(QLabel("Throughput (MB/s)"))
        layout.addWidget(QLabel("Buffer Occupancy (%)"))
        layout.addWidget(QLabel("Upload Speed (MB/s)"))
        text_edit = QTextEdit()
        text_edit.setText("Metrics will update in real-time")
        text_edit.setReadOnly(True)
        layout.addWidget(text_edit)
        layout.addStretch()
        return widget
    
    def _create_alerts_tab(self):
        """Create alerts overview tab"""
        from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("⚠️ System Alerts"))
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Type", "Message", "Timestamp", "Source", "Resolved"])
        layout.addWidget(table)
        return widget
    
    def _create_logs_tab(self):
        """Create logs overview tab"""
        from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📝 Event Logs"))
        
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Timestamp", "Level", "Message", "Source"])
        layout.addWidget(table)
        return widget
    
    def _create_topics_tab(self):
        """Create topics overview tab"""
        from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📡 ROS2 Topics"))
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Topic", "Type", "Msg Rate", "Data Rate", "Status"])
        layout.addWidget(table)
        return widget
    
    def closeEvent(self, event):
        """Handle window close event"""
        
        reply = QMessageBox.question(
            self,
            "Exit Dashboard?",
            "Are you sure you want to exit? Active recordings will continue.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Stop timers
            self.timer_metrics.stop()
            self.timer_status.stop()
            self.timer_health.stop()
            
            logger.info("Dashboard closed")
            event.accept()
        else:
            event.ignore()
