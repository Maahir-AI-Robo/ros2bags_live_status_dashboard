"""ROS2 Live Recorder Module"""

__version__ = "1.0.0"
__author__ = "ROS2 Recorder Team"

from .node import RecorderNode
from .config import RecorderConfig

__all__ = ["RecorderNode", "RecorderConfig"]
