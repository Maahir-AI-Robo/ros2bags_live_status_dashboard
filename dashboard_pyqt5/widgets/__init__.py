"""Dashboard Widgets - All UI components"""

from dashboard_pyqt5.widgets.session_tab import SessionTabWidget
from dashboard_pyqt5.widgets.panels import (
    MetricsPanelWidget,
    AlertsPanelWidget,
    LogsPanelWidget,
    ControlsPanelWidget,
    AnalyticsPanelWidget,
    FileBrowserWidget,
)
from dashboard_pyqt5.widgets.segment_timeline import SegmentTimelineWidget
from dashboard_pyqt5.widgets.topic_visualizer import TopicVisualizerWidget
from dashboard_pyqt5.widgets.metrics_chart import MetricsChartWidget

__all__ = [
    'SessionTabWidget',
    'MetricsPanelWidget',
    'AlertsPanelWidget',
    'LogsPanelWidget',
    'ControlsPanelWidget',
    'AnalyticsPanelWidget',
    'FileBrowserWidget',
    'SegmentTimelineWidget',
    'TopicVisualizerWidget',
    'MetricsChartWidget',
]
