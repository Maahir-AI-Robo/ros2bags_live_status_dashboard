"""Metrics, Alerts, Logs, Controls Panels - Additional dashboard widgets"""

import logging
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QTextEdit, QPushButton, QLabel, QComboBox, QSpinBox, QCheckBox
)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QColor

logger = logging.getLogger(__name__)


class MetricsPanelWidget(QWidget):
    """Live metrics display panel"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        self.label_metrics = QLabel("Live Metrics")
        layout.addWidget(self.label_metrics)
        
        # Metrics table
        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Metric", "Value"])
        layout.addWidget(self.table)
    
    def update_metrics(self, metrics):
        """Update metrics display"""
        
        if not metrics:
            return
        
        self.table.setRowCount(len(metrics))
        
        for row, (key, value) in enumerate(metrics.items()):
            self.table.setItem(row, 0, QTableWidgetItem(str(key)))
            self.table.setItem(row, 1, QTableWidgetItem(str(value)))


class AlertsPanelWidget(QWidget):
    """System alerts and warnings display"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        label = QLabel("System Alerts")
        layout.addWidget(label)
        
        # Alerts table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Severity", "Message", "Time", "Action"])
        layout.addWidget(self.table)
    
    def add_alert(self, alert_data):
        """Add an alert"""
        
        row = self.table.rowCount()
        self.table.insertRow(row)
        
        severity = alert_data.get("type", "info")
        message = alert_data.get("message", "")
        timestamp = alert_data.get("timestamp", "now")
        
        # Color by severity
        color_map = {
            "error": QColor(255, 100, 100),
            "warning": QColor(255, 200, 100),
            "info": QColor(100, 200, 255)
        }
        
        self.table.setItem(row, 0, QTableWidgetItem(severity))
        self.table.setItem(row, 1, QTableWidgetItem(message))
        self.table.setItem(row, 2, QTableWidgetItem(str(timestamp)))
        
        # Color the row
        for col in range(4):
            item = self.table.item(row, col)
            if item:
                item.setBackground(color_map.get(severity, QColor(100, 100, 100)))


class LogsPanelWidget(QWidget):
    """Event logs display"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        label = QLabel("Event Logs")
        layout.addWidget(label)
        
        # Log display
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        
        # Controls
        ctrl_layout = QHBoxLayout()
        
        self.btn_clear = QPushButton("Clear")
        self.btn_clear.clicked.connect(self._clear_logs)
        ctrl_layout.addWidget(self.btn_clear)
        
        self.btn_export = QPushButton("Export")
        ctrl_layout.addWidget(self.btn_export)
        
        layout.addLayout(ctrl_layout)
    
    def add_log(self, source, message, level="info"):
        """Add a log entry"""
        
        timestamp = QDateTime.currentDateTime().toString("hh:mm:ss")
        log_line = f"[{timestamp}] {source}: {message}\n"
        
        self.log_text.append(log_line)
    
    def _clear_logs(self):
        """Clear all logs"""
        self.log_text.clear()


class ControlsPanelWidget(QWidget):
    """Recording controls panel"""
    
    def __init__(self, api_client):
        super().__init__()
        
        self.api_client = api_client
        
        layout = QVBoxLayout(self)
        
        label = QLabel("Recording Controls")
        layout.addWidget(label)
        
        # Compression selector
        layout.addWidget(QLabel("Compression:"))
        self.combo_compression = QComboBox()
        self.combo_compression.addItems(["zstd", "lz4", "none"])
        layout.addWidget(self.combo_compression)
        
        # Buffer size
        layout.addWidget(QLabel("Buffer Size (MB):"))
        self.spin_buffer = QSpinBox()
        self.spin_buffer.setRange(100, 10000)
        self.spin_buffer.setValue(2048)
        layout.addWidget(self.spin_buffer)
        
        # Encryption
        self.check_encryption = QCheckBox("Enable Encryption")
        layout.addWidget(self.check_encryption)
        
        layout.addStretch()


class AnalyticsPanelWidget(QWidget):
    """Analytics and performance monitoring"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        label = QLabel("Analytics")
        layout.addWidget(label)
        
        # Analytics display
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)


class FileBrowserWidget(QWidget):
    """File browser for recorded segments"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        label = QLabel("Storage Browser")
        layout.addWidget(label)
        
        # File tree would go here
        self.tree = QTableWidget()
        self.tree.setColumnCount(3)
        self.tree.setHorizontalHeaderLabels(["Name", "Size", "Modified"])
        layout.addWidget(self.tree)
