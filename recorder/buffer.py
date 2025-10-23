"""Per-topic message buffering with timestamp alignment."""

from typing import Dict, List, Optional, Deque
from collections import deque
from dataclasses import dataclass, field
import threading
import time


@dataclass
class Message:
    """Buffered message with metadata."""
    topic: str
    data: bytes
    timestamp_ns: int
    sequence: int


class MessageBuffer:
    """Thread-safe message buffer with timestamp alignment."""
    
    def __init__(self, config):
        """
        Initialize message buffer.
        
        Args:
            config: Buffer configuration (RecorderConfig or Dict)
        """
        self.config = config
        self.buffers: Dict[str, Deque[Message]] = {}
        self.locks: Dict[str, threading.Lock] = {}
        self.stats: Dict[str, Dict] = {}
        
        # Handle both RecorderConfig object and dict
        if hasattr(config, 'buffering'):
            # It's a RecorderConfig object
            buffering = config.buffering
            self.per_topic_max = buffering.per_topic_max_size_mb * 1024 * 1024
            self.global_max = buffering.global_max_size_mb * 1024 * 1024
        else:
            # It's a dict
            self.per_topic_max = config['per_topic_max_size_mb'] * 1024 * 1024
            self.global_max = config['global_max_size_mb'] * 1024 * 1024
        
        self.current_global_size = 0
        self.global_lock = threading.Lock()
        
    def add_message(self, topic: str, msg: bytes, timestamp_ns: int) -> bool:
        """
        Add message to buffer.
        
        Args:
            topic: Topic name
            msg: Serialized message data
            timestamp_ns: Message timestamp
            
        Returns:
            True if added, False if dropped due to overflow
        """
        msg_size = len(msg)
        
        # Check global limit
        with self.global_lock:
            if self.current_global_size + msg_size > self.global_max:
                # Drop oldest message from buffer
                removed = self._drop_oldest_message()
                if removed == 0:  # Still can't fit
                    return False
                self.current_global_size -= removed
        
        # Initialize topic if needed
        if topic not in self.buffers:
            with self.global_lock:
                self.buffers[topic] = deque()
                self.locks[topic] = threading.Lock()
                self.stats[topic] = {'current_size': 0, 'dropped': 0, 'total': 0}
        
        topic_lock = self.locks[topic]
        
        # Check per-topic limit
        with topic_lock:
            if self.stats[topic]['current_size'] + msg_size > self.per_topic_max:
                # Drop oldest message from this topic
                if self.buffers[topic]:
                    old_msg = self.buffers[topic].popleft()
                    old_size = len(old_msg.data)
                    self.stats[topic]['current_size'] -= old_size
                    with self.global_lock:
                        self.current_global_size -= old_size
                    self.stats[topic]['dropped'] += 1
                else:
                    return False
            
            # Add message
            sequence = self.stats[topic]['total']
            message = Message(topic=topic, data=msg, timestamp_ns=timestamp_ns, sequence=sequence)
            self.buffers[topic].append(message)
            
            self.stats[topic]['current_size'] += msg_size
            self.stats[topic]['total'] += 1
            
            with self.global_lock:
                self.current_global_size += msg_size
        
        return True
    
    def get_aligned_batch(self, window_ns: int) -> Dict[str, List[Message]]:
        """
        Get timestamp-aligned batch of messages.
        
        Args:
            window_ns: Alignment window in nanoseconds
            
        Returns:
            Dictionary of topic -> messages within alignment window
        """
        result: Dict[str, List[Message]] = {}
        
        if not self.buffers or not self.buffers[list(self.buffers.keys())[0]]:
            return result
        
        # Find minimum timestamp across all topics
        min_timestamp_ns = float('inf')
        for topic_lock, buffer in zip(
            (self.locks[t] for t in self.buffers),
            self.buffers.values()
        ):
            with topic_lock:
                if buffer:
                    min_timestamp_ns = min(min_timestamp_ns, buffer[0].timestamp_ns)
        
        if min_timestamp_ns == float('inf'):
            return result
        
        # Extract messages within window
        window_end = min_timestamp_ns + window_ns
        
        for topic, buffer in self.buffers.items():
            topic_lock = self.locks[topic]
            with topic_lock:
                messages = []
                while buffer and buffer[0].timestamp_ns <= window_end:
                    msg = buffer.popleft()
                    messages.append(msg)
                    self.stats[topic]['current_size'] -= len(msg.data)
                    with self.global_lock:
                        self.current_global_size -= len(msg.data)
                
                if messages:
                    result[topic] = messages
        
        return result
    
    def get_occupancy(self, topic: str) -> float:
        """
        Get buffer occupancy percentage for a topic.
        
        Args:
            topic: Topic name
            
        Returns:
            Occupancy as percentage (0-100)
        """
        if topic not in self.stats:
            return 0.0
        
        current_size = self.stats[topic]['current_size']
        if self.per_topic_max == 0:
            return 0.0
        
        return (current_size / self.per_topic_max) * 100
    
    def get_global_occupancy(self) -> float:
        """Get global buffer occupancy percentage."""
        if self.global_max == 0:
            return 0.0
        
        return (self.current_global_size / self.global_max) * 100
    
    def clear_topic(self, topic: str) -> None:
        """Clear buffer for a specific topic."""
        if topic in self.buffers:
            with self.locks[topic]:
                size = self.stats[topic]['current_size']
                self.buffers[topic].clear()
                self.stats[topic]['current_size'] = 0
                with self.global_lock:
                    self.current_global_size -= size
    
    def get_stats(self) -> Dict:
        """Get buffer statistics."""
        stats_copy = {}
        for topic, stat in self.stats.items():
            stats_copy[topic] = stat.copy()
        
        return {
            'per_topic': stats_copy,
            'global_size_mb': self.current_global_size / (1024 * 1024),
            'global_max_mb': self.global_max / (1024 * 1024),
            'occupancy_percent': self.get_global_occupancy()
        }
    
    def _drop_oldest_message(self) -> int:
        """Drop oldest message from any buffer. Returns size of dropped message."""
        oldest_topic = None
        oldest_timestamp = float('inf')
        
        for topic, buffer in self.buffers.items():
            with self.locks[topic]:
                if buffer and buffer[0].timestamp_ns < oldest_timestamp:
                    oldest_topic = topic
                    oldest_timestamp = buffer[0].timestamp_ns
        
        if oldest_topic is None:
            return 0
        
        with self.locks[oldest_topic]:
            if self.buffers[oldest_topic]:
                msg = self.buffers[oldest_topic].popleft()
                self.stats[oldest_topic]['current_size'] -= len(msg.data)
                self.stats[oldest_topic]['dropped'] += 1
                return len(msg.data)
        
        return 0
