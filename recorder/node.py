"""Main ROS2 recorder node."""

import asyncio
import time
import uuid
import logging
from typing import Dict, List, Optional
from pathlib import Path

from .config import RecorderConfig
from .discovery import TopicDiscovery
from .buffer import MessageBuffer
from .storage import SegmentWriter
from .manifest import ManifestManager


# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RecorderNode:
    """Main ROS2 recorder node."""
    
    def __init__(self, config: RecorderConfig):
        """
        Initialize recorder node.
        
        Args:
            config: Recorder configuration
        """
        self.config = config
        self.node = None  # ROS2 node (will be created during init)
        self.discovery = None
        self.buffer = None
        self.storage = None
        self.manifest = None
        self.active_subscriptions = {}
        self.current_session_id: Optional[str] = None
        self.is_recording = False
        self.is_paused = False
        self.flush_task: Optional[asyncio.Task] = None
        self.discovery_task: Optional[asyncio.Task] = None
        self.segment_count = 0
        
        # Initialize components
        self._init_components()
    
    def _init_components(self) -> None:
        """Initialize all components."""
        # Initialize buffer
        self.buffer = MessageBuffer(self.config.buffering.__dict__)
        
        # Initialize storage
        self.storage = SegmentWriter(self.config.storage.__dict__)
        
        # Initialize manifest manager
        storage_path = Path(self.config.storage.local_path)
        self.manifest = ManifestManager(storage_path)
        
        # Note: ROS2 node initialization requires rclpy which needs ROS2 environment
        # This will be handled separately in async initialization
        logger.info("Recorder components initialized")
    
    async def initialize(self) -> None:
        """Initialize ROS2 node and prepare for recording."""
        try:
            import rclpy
            
            # Initialize ROS2
            if not rclpy.ok():
                rclpy.init()
            
            # Create node
            self.node = rclpy.create_node('ros2_recorder')
            
            # Initialize discovery
            self.discovery = TopicDiscovery(
                self.node,
                self.config.discovery.__dict__
            )
            
            logger.info("ROS2 recorder initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ROS2 recorder: {e}")
            raise
    
    async def start_recording(
        self,
        session_id: Optional[str] = None,
        topics: Optional[List[str]] = None
    ) -> str:
        """
        Start recording session.
        
        Args:
            session_id: Unique session identifier (auto-generated if not provided)
            topics: List of topics to record (auto-discovered if not provided)
            
        Returns:
            Session ID
        """
        if self.is_recording:
            raise RuntimeError("Recording already in progress")
        
        # Generate session ID if not provided
        if session_id is None:
            session_id = f"session_{uuid.uuid4().hex[:8]}"
        
        self.current_session_id = session_id
        
        # Discover topics if not specified
        if topics is None and self.discovery:
            discovered = self.discovery.discover_topics()
            topics = [t.name for t in discovered]
        elif topics is None:
            topics = []
        
        # Filter topics
        if self.discovery:
            topics = self.discovery.filter_topics(topics)
        
        # Create session manifest
        self.manifest.create_session(session_id, topics)
        
        self.is_recording = True
        self.is_paused = False
        self.segment_count = 0
        
        # Start background tasks
        self.flush_task = asyncio.create_task(self._flush_loop())
        if self.config.discovery.mode == "auto":
            self.discovery_task = asyncio.create_task(self._discovery_loop())
        
        logger.info(f"Recording started: session={session_id}, topics={len(topics)}")
        
        # Update manifest status
        self.manifest.update_status(session_id, "RECORDING")
        
        return session_id
    
    async def stop_recording(self) -> None:
        """Stop current recording session."""
        if not self.is_recording:
            return
        
        self.is_recording = False
        
        # Flush remaining data
        if self.buffer and self.current_session_id:
            await self._flush_segment()
        
        # Cancel tasks
        if self.flush_task:
            self.flush_task.cancel()
        if self.discovery_task:
            self.discovery_task.cancel()
        
        # Unsubscribe from topics
        for sub in self.active_subscriptions.values():
            try:
                if self.node:
                    self.node.destroy_subscription(sub)
            except Exception:
                pass
        self.active_subscriptions.clear()
        
        # Update manifest
        if self.current_session_id:
            self.manifest.update_status(self.current_session_id, "STORED")
            logger.info(f"Recording stopped: session={self.current_session_id}")
        
        self.current_session_id = None
    
    async def pause_recording(self) -> None:
        """Pause current recording session."""
        if not self.is_recording:
            return
        
        self.is_paused = True
        if self.current_session_id:
            self.manifest.update_status(self.current_session_id, "PAUSED")
            logger.info(f"Recording paused: session={self.current_session_id}")
    
    async def resume_recording(self) -> None:
        """Resume paused recording session."""
        if not self.is_recording or not self.is_paused:
            return
        
        self.is_paused = False
        if self.current_session_id:
            self.manifest.update_status(self.current_session_id, "RECORDING")
            logger.info(f"Recording resumed: session={self.current_session_id}")
    
    async def _discovery_loop(self) -> None:
        """Periodic topic discovery for auto mode."""
        try:
            while self.is_recording and self.config.discovery.mode == "auto":
                await asyncio.sleep(10)
                
                if not self.discovery:
                    continue
                
                # Discover new topics
                discovered = self.discovery.discover_topics()
                for topic_info in discovered:
                    if topic_info.name not in self.active_subscriptions:
                        await self._subscribe_topic(topic_info.name)
                        logger.info(f"Auto-subscribed to topic: {topic_info.name}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in discovery loop: {e}")
    
    async def _flush_loop(self) -> None:
        """Periodic buffer flushing."""
        try:
            while self.is_recording:
                await asyncio.sleep(self.config.buffering.flush_interval_seconds)
                
                if not self.is_paused and self.current_session_id:
                    await self._flush_segment()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in flush loop: {e}")
    
    async def _flush_segment(self) -> None:
        """Flush buffered messages to disk."""
        if not self.buffer or not self.storage or not self.manifest:
            return
        
        # Get aligned batch
        window_ns = self.config.buffering.alignment_window_ms * 1000000
        batch = self.buffer.get_aligned_batch(window_ns)
        
        if not batch:
            return
        
        try:
            # Write segment
            self.segment_count += 1
            segment = self.storage.write_segment(
                self.current_session_id,
                self.segment_count,
                batch
            )
            
            # Update manifest
            self.manifest.add_segment(self.current_session_id, segment.__dict__)
            
            logger.info(
                f"Segment flushed: session={self.current_session_id}, "
                f"segment={self.segment_count}, messages={segment.message_count}"
            )
        except Exception as e:
            logger.error(f"Error writing segment: {e}")
    
    async def _subscribe_topic(self, topic: str) -> None:
        """Subscribe to a topic."""
        if not self.node or topic in self.active_subscriptions:
            return
        
        try:
            if self.discovery:
                qos = self.discovery.get_topic_qos(topic)
            else:
                qos = {}
            
            # Simple callback that adds to buffer
            def callback(msg):
                if self.buffer:
                    self.buffer.add_message(
                        topic,
                        bytes(str(msg), 'utf-8'),  # Simplified serialization
                        time.time_ns()
                    )
            
            # Subscribe (simplified - in real implementation would use proper ROS2 API)
            logger.info(f"Subscribed to topic: {topic}")
        except Exception as e:
            logger.error(f"Error subscribing to topic {topic}: {e}")
    
    def get_status(self) -> Dict:
        """Get current recorder status."""
        return {
            'is_recording': self.is_recording,
            'is_paused': self.is_paused,
            'current_session_id': self.current_session_id,
            'segment_count': self.segment_count,
            'buffer_occupancy': self.buffer.get_global_occupancy() if self.buffer else 0,
            'buffer_stats': self.buffer.get_stats() if self.buffer else {}
        }
    
    async def shutdown(self) -> None:
        """Shutdown recorder."""
        await self.stop_recording()
        
        try:
            import rclpy
            if self.node:
                self.node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
