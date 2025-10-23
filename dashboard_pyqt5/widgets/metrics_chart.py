"""
Metrics Chart Widget

Real-time line charts for:
- Message rate (Hz)
- Byte throughput (MB/s)
- Buffer occupancy (%)
- Upload speed (Mbps)
"""

import logging
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt
import pyqtgraph as pg
from collections import deque
from datetime import datetime

logger = logging.getLogger(__name__)


class MetricsChartWidget(QWidget):
    """Real-time metrics visualization"""
    
    def __init__(self, api_client, max_points=300):
        super().__init__()
        
        self.api_client = api_client
        self.max_points = max_points
        
        # Data storage (last 5 minutes at 1 Hz)
        self.timestamps = deque(maxlen=max_points)
        self.message_rate = deque(maxlen=max_points)
        self.throughput = deque(maxlen=max_points)
        self.buffer_occupancy = deque(maxlen=max_points)
        self.upload_speed = deque(maxlen=max_points)
        
        self._setup_ui()
        self.is_paused = False
    
    def _setup_ui(self):
        """Setup plot widgets"""
        
        layout = QVBoxLayout(self)
        
        # Controls
        ctrl_layout = QHBoxLayout()
        
        self.btn_pause = QPushButton("⏸ Pause Charts")
        self.btn_pause.setCheckable(True)
        self.btn_pause.toggled.connect(self._on_pause_charts)
        ctrl_layout.addWidget(self.btn_pause)
        
        self.btn_clear = QPushButton("🗑 Clear")
        self.btn_clear.clicked.connect(self._clear_data)
        ctrl_layout.addWidget(self.btn_clear)
        
        self.btn_zoom = QPushButton("📈 Zoom")
        self.btn_zoom.clicked.connect(self._toggle_zoom)
        ctrl_layout.addWidget(self.btn_zoom)
        
        ctrl_layout.addStretch()
        layout.addLayout(ctrl_layout)
        
        # Create plot window
        self.plot_widget = pg.GraphicsLayoutWidget()
        layout.addWidget(self.plot_widget)
        
        # Create 4 subplots
        self.plot_widget.setBackground((30, 30, 30))
        
        # Message rate (Hz)
        self.p_rate = self.plot_widget.addPlot(row=0, col=0, title="Message Rate (Hz)")
        self.p_rate.setLabel('left', 'Hz')
        self.p_rate.setLabel('bottom', 'Time')
        self.curve_rate = self.p_rate.plot(pen=pg.mkPen('cyan', width=2))
        
        # Throughput (MB/s)
        self.p_throughput = self.plot_widget.addPlot(row=0, col=1, title="Throughput (MB/s)")
        self.p_throughput.setLabel('left', 'MB/s')
        self.p_throughput.setLabel('bottom', 'Time')
        self.curve_throughput = self.p_throughput.plot(pen=pg.mkPen('lime', width=2))
        
        # Buffer occupancy (%)
        self.p_buffer = self.plot_widget.addPlot(row=1, col=0, title="Buffer Occupancy (%)")
        self.p_buffer.setLabel('left', '%')
        self.p_buffer.setLabel('bottom', 'Time')
        self.p_buffer.setYRange(0, 100)
        self.curve_buffer = self.p_buffer.plot(pen=pg.mkPen('yellow', width=2))
        
        # Upload speed (Mbps)
        self.p_upload = self.plot_widget.addPlot(row=1, col=1, title="Upload Speed (Mbps)")
        self.p_upload.setLabel('left', 'Mbps')
        self.p_upload.setLabel('bottom', 'Time')
        self.curve_upload = self.p_upload.plot(pen=pg.mkPen('magenta', width=2))
        
        # Link x-axes for synchronized zoom
        self.p_throughput.setXLink(self.p_rate)
        self.p_buffer.setXLink(self.p_rate)
        self.p_upload.setXLink(self.p_rate)
    
    def update_metrics(self, metrics):
        """Update metrics data"""
        
        if self.is_paused:
            return
        
        try:
            timestamp = len(self.timestamps)
            
            # Extract metrics
            rate = metrics.get('message_rate_hz', 0)
            throughput = metrics.get('throughput_mbps', 0)
            buffer_pct = metrics.get('buffer_occupancy_pct', 0)
            upload = metrics.get('upload_speed_mbps', 0)
            
            # Append to history
            self.timestamps.append(timestamp)
            self.message_rate.append(rate)
            self.throughput.append(throughput)
            self.buffer_occupancy.append(min(buffer_pct, 100))
            self.upload_speed.append(upload)
            
            # Update plots
            self._update_plots()
            
        except Exception as e:
            logger.error(f"Error updating metrics: {e}")
    
    def _update_plots(self):
        """Update plot displays"""
        
        try:
            t = list(self.timestamps)
            
            self.curve_rate.setData(t, list(self.message_rate))
            self.curve_throughput.setData(t, list(self.throughput))
            self.curve_buffer.setData(t, list(self.buffer_occupancy))
            self.curve_upload.setData(t, list(self.upload_speed))
            
        except Exception as e:
            logger.debug(f"Error updating plots: {e}")
    
    def _on_pause_charts(self, checked):
        """Pause/resume chart updates"""
        
        self.is_paused = checked
        self.btn_pause.setText("▶ Resume Charts" if checked else "⏸ Pause Charts")
    
    def _clear_data(self):
        """Clear all data"""
        
        self.timestamps.clear()
        self.message_rate.clear()
        self.throughput.clear()
        self.buffer_occupancy.clear()
        self.upload_speed.clear()
        self._update_plots()
    
    def _toggle_zoom(self):
        """Toggle zoom mode"""
        
        # TODO: Implement zoom functionality
        pass
