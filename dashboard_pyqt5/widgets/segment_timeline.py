"""
Segment Timeline Widget

Displays horizontal timeline of recorded segments with:
- Segment start/end times
- File sizes
- Upload status color coding
- Click to view details
"""

import logging
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from PyQt5.QtCore import Qt, QRect
from PyQt5.QtGui import QPainter, QColor, QFont

logger = logging.getLogger(__name__)


class SegmentTimelineWidget(QWidget):
    """Horizontal timeline view of segments"""
    
    def __init__(self, api_client):
        super().__init__()
        
        self.api_client = api_client
        self.segments = []
        self.setMinimumHeight(100)
        
        logger.info("Segment timeline initialized")
    
    def update_segments(self, segments):
        """Update segment data"""
        
        self.segments = segments
        self.update()  # Trigger repaint
    
    def paintEvent(self, event):
        """Draw the timeline"""
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # Draw background
        painter.fillRect(0, 0, width, height, QColor(40, 40, 40))
        
        if not self.segments:
            painter.drawText(
                QRect(0, 0, width, height),
                Qt.AlignCenter,
                "No segments recorded"
            )
            return
        
        # Calculate segment positions
        segment_height = height - 40
        margin = 20
        
        # Get time range
        if self.segments:
            min_time = min(s.get("start_time", 0) for s in self.segments)
            max_time = max(s.get("end_time", 0) for s in self.segments)
            time_range = max_time - min_time or 1
            
            # Draw each segment
            for segment in self.segments:
                start = segment.get("start_time", 0)
                end = segment.get("end_time", 0)
                size = segment.get("size_bytes", 0)
                uploaded = segment.get("uploaded", False)
                
                # Calculate positions
                x_start = int((start - min_time) / time_range * (width - 2 * margin) + margin)
                x_end = int((end - min_time) / time_range * (width - 2 * margin) + margin)
                
                # Color by upload status
                if uploaded:
                    color = QColor(0, 200, 0)  # Green
                else:
                    color = QColor(200, 100, 0)  # Orange
                
                # Draw segment rectangle
                painter.fillRect(
                    QRect(x_start, margin, x_end - x_start, segment_height),
                    color
                )
                painter.drawRect(
                    QRect(x_start, margin, x_end - x_start, segment_height)
                )
                
                # Draw size label
                size_mb = size / (1024 * 1024)
                text = f"{size_mb:.1f}MB"
                painter.drawText(
                    QRect(x_start, margin + segment_height + 5, x_end - x_start, 20),
                    Qt.AlignCenter,
                    text
                )
        
        painter.end()
