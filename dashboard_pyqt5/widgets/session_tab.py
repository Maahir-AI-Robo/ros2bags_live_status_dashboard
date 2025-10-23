"""
Session Tab Widget

Represents a single recording session with:
- Topic visualization
- Real-time metrics charts
- Session controls
- Segment timeline
"""

import logging
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPushButton, QComboBox, QLabel, QLineEdit
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont

from .metrics_chart import MetricsChartWidget
from .topic_visualizer import TopicVisualizerWidget
from .segment_timeline import SegmentTimelineWidget

logger = logging.getLogger(__name__)


class SessionTabWidget(QWidget):
    """Tab widget for a single recording session"""
    
    session_started = pyqtSignal(str)  # session_id
    session_stopped = pyqtSignal(str)  # session_id
    
    def __init__(self, api_client):
        super().__init__()
        
        self.api_client = api_client
        self.session_id = None
        self.is_recording = False
        
        self._setup_ui()
        self._setup_timers()
        
        logger.info("Session tab created")
    
    def _setup_ui(self):
        """Setup UI components"""
        
        layout = QVBoxLayout(self)
        
        # Session header
        header = self._create_header()
        layout.addWidget(header)
        
        # Main splitter with charts and visualizations
        splitter = QSplitter(Qt.Horizontal)
        
        # Left: Topic stream visualizer
        self.topic_viz = TopicVisualizerWidget(self.api_client)
        splitter.addWidget(self.topic_viz)
        
        # Right: Metrics charts
        self.metrics_chart = MetricsChartWidget(self.api_client)
        splitter.addWidget(self.metrics_chart)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)
        
        # Bottom: Segment timeline
        self.segment_timeline = SegmentTimelineWidget(self.api_client)
        layout.addWidget(self.segment_timeline)
        
        layout.setStretchFactor(splitter, 1)
        layout.setStretchFactor(self.segment_timeline, 0)
    
    def _create_header(self):
        """Create session header with controls"""
        
        header = QWidget()
        layout = QHBoxLayout(header)
        
        # Session ID
        self.label_session = QLabel("Session ID:")
        self.input_session = QLineEdit()
        self.input_session.setText(f"session-{id(self)}")
        self.session_id = self.input_session.text()
        
        # Status indicator
        self.label_status = QLabel("● Ready")
        self.label_status.setStyleSheet("color: green; font-weight: bold;")
        
        # Topic selector
        label_topics = QLabel("Topics:")
        self.combo_topics = QComboBox()
        self.combo_topics.addItem("Auto-discover")
        self.combo_topics.addItem("Manual select")
        
        # Duration
        self.label_duration = QLabel("Duration: 0:00:00")
        
        # Data rate
        self.label_rate = QLabel("Rate: 0 MB/s")
        
        layout.addWidget(self.label_session)
        layout.addWidget(self.input_session)
        layout.addWidget(self.label_status)
        layout.addStretch()
        layout.addWidget(label_topics)
        layout.addWidget(self.combo_topics)
        layout.addStretch()
        layout.addWidget(self.label_duration)
        layout.addWidget(self.label_rate)
        
        return header
    
    def _setup_timers(self):
        """Setup update timers"""
        
        self.timer_update = QTimer()
        self.timer_update.timeout.connect(self._update_session)
    
    def start_recording(self):
        """Start recording session"""
        
        try:
            self.session_id = self.input_session.text()
            response = self.api_client.recorder_control("START", self.session_id)
            
            if response.get("success"):
                self.is_recording = True
                self.label_status.setText("● Recording")
                self.label_status.setStyleSheet("color: red; font-weight: bold;")
                self.timer_update.start(1000)  # Update every second
                self.session_started.emit(self.session_id)
                logger.info(f"Session {self.session_id} started")
            else:
                logger.error(f"Failed to start session: {response}")
        except Exception as e:
            logger.error(f"Error starting recording: {e}")
    
    def pause_recording(self):
        """Pause recording session"""
        
        try:
            response = self.api_client.recorder_control("PAUSE", self.session_id)
            
            if response.get("success"):
                self.label_status.setText("● Paused")
                self.label_status.setStyleSheet("color: orange; font-weight: bold;")
                logger.info(f"Session {self.session_id} paused")
        except Exception as e:
            logger.error(f"Error pausing recording: {e}")
    
    def stop_recording(self):
        """Stop recording session"""
        
        try:
            response = self.api_client.recorder_control("STOP", self.session_id)
            
            if response.get("success"):
                self.is_recording = False
                self.label_status.setText("● Stopped")
                self.label_status.setStyleSheet("color: gray; font-weight: bold;")
                self.timer_update.stop()
                self.session_stopped.emit(self.session_id)
                logger.info(f"Session {self.session_id} stopped")
        except Exception as e:
            logger.error(f"Error stopping recording: {e}")
    
    def _update_session(self):
        """Update session metrics and UI"""
        
        try:
            session = self.api_client.get_session(self.session_id)
            
            if session:
                # Update metrics display
                metrics = session.get("metrics", {})
                duration = session.get("duration_seconds", 0)
                data_rate = metrics.get("data_rate_mbps", 0)
                
                self.label_duration.setText(f"Duration: {self._format_duration(duration)}")
                self.label_rate.setText(f"Rate: {data_rate:.2f} MB/s")
                
                # Update visualizations
                self.metrics_chart.update_metrics(metrics)
                self.segment_timeline.update_segments(session.get("segments", []))
                
        except Exception as e:
            logger.debug(f"Could not update session: {e}")
    
    @staticmethod
    def _format_duration(seconds):
        """Format duration in HH:MM:SS format"""
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
