"""
Topic Visualizer Widget

Displays live visualization of camera and other visual topics.
Supports:
- Camera feed display
- Frame toggling (raw vs compressed)
- Zoom/pan controls
"""

import logging
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt, QTimer
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class TopicVisualizerWidget(QWidget):
    """Live visualization of camera and sensor topics"""
    
    def __init__(self, api_client):
        super().__init__()
        
        self.api_client = api_client
        self.current_frame = None
        self.is_paused = False
        
        self._setup_ui()
        
        # Update timer for frame fetch
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)
    
    def _setup_ui(self):
        """Setup UI"""
        
        layout = QVBoxLayout(self)
        
        # Controls
        ctrl_layout = QHBoxLayout()
        
        self.label_topic = QLabel("Topic: /camera/image_raw")
        ctrl_layout.addWidget(self.label_topic)
        
        self.btn_pause = QPushButton("⏸ Pause")
        self.btn_pause.setCheckable(True)
        self.btn_pause.toggled.connect(self._on_pause)
        ctrl_layout.addWidget(self.btn_pause)
        
        self.btn_zoom_in = QPushButton("🔍+")
        ctrl_layout.addWidget(self.btn_zoom_in)
        
        self.btn_zoom_out = QPushButton("🔍-")
        ctrl_layout.addWidget(self.btn_zoom_out)
        
        self.btn_fullscreen = QPushButton("⛶ Fullscreen")
        ctrl_layout.addWidget(self.btn_fullscreen)
        
        layout.addLayout(ctrl_layout)
        
        # Frame display
        self.label_frame = QLabel()
        self.label_frame.setAlignment(Qt.AlignCenter)
        self.label_frame.setMinimumHeight(300)
        self.label_frame.setStyleSheet("background-color: black;")
        layout.addWidget(self.label_frame)
    
    def start(self):
        """Start updating frames"""
        self.timer.start(100)  # 10 FPS
    
    def stop(self):
        """Stop updating frames"""
        self.timer.stop()
    
    def _update_frame(self):
        """Fetch and display latest frame"""
        
        if self.is_paused:
            return
        
        try:
            # TODO: Fetch frame from API
            # For now, display placeholder
            pixmap = QPixmap(640, 480)
            pixmap.fill(Qt.black)
            self.label_frame.setPixmap(pixmap)
            
        except Exception as e:
            logger.debug(f"Error updating frame: {e}")
    
    def _on_pause(self, checked):
        """Handle pause button"""
        self.is_paused = checked
        self.btn_pause.setText("▶ Resume" if checked else "⏸ Pause")
