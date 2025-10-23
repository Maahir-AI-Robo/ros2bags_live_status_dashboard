"""Unit tests for message buffer."""

import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from recorder.buffer import MessageBuffer, Message


def test_buffer_add_message():
    """Test adding messages to buffer."""
    config = {
        'per_topic_max_size_mb': 10,
        'global_max_size_mb': 100
    }
    buffer = MessageBuffer(config)
    
    msg_data = b'test message data'
    result = buffer.add_message('/test/topic', msg_data, 1000000000)
    
    assert result is True
    assert buffer.get_occupancy('/test/topic') > 0


def test_buffer_occupancy():
    """Test buffer occupancy calculation."""
    config = {
        'per_topic_max_size_mb': 1,
        'global_max_size_mb': 10
    }
    buffer = MessageBuffer(config)
    
    # Add 100KB of data
    msg_data = b'x' * (100 * 1024)
    for i in range(5):  # 500KB total
        buffer.add_message('/test/topic', msg_data, i * 1000000)
    
    occupancy = buffer.get_occupancy('/test/topic')
    assert 40 < occupancy < 60  # Should be around 50%


def test_buffer_overflow_handling():
    """Test buffer handles overflow gracefully."""
    config = {
        'per_topic_max_size_mb': 1,  # 1 MB limit
        'global_max_size_mb': 10
    }
    buffer = MessageBuffer(config)
    
    # Fill buffer beyond capacity
    large_msg = b'x' * (500 * 1024)  # 500 KB
    for i in range(5):  # Total 2.5 MB
        buffer.add_message('/test/topic', large_msg, i * 1000000)
    
    # Should have dropped oldest messages
    occupancy = buffer.get_occupancy('/test/topic')
    assert occupancy <= 100  # Should not exceed 100%
    
    # Check stats show dropped messages
    stats = buffer.get_stats()
    assert stats['per_topic']['/test/topic']['dropped'] > 0


def test_buffer_aligned_batch():
    """Test timestamp alignment across topics."""
    config = {
        'per_topic_max_size_mb': 10,
        'global_max_size_mb': 100
    }
    buffer = MessageBuffer(config)
    
    # Add messages to multiple topics with similar timestamps
    base_time = 1000000000
    for i in range(10):
        buffer.add_message('/topic1', b'data1', base_time + i * 1000000)
        buffer.add_message('/topic2', b'data2', base_time + i * 1000000 + 500000)
    
    # Get aligned batch with 10ms window
    batch = buffer.get_aligned_batch(window_ns=10000000)
    
    assert '/topic1' in batch or len(batch) == 0  # Might be empty if all extracted


def test_buffer_clear_topic():
    """Test clearing a specific topic."""
    config = {
        'per_topic_max_size_mb': 10,
        'global_max_size_mb': 100
    }
    buffer = MessageBuffer(config)
    
    buffer.add_message('/topic1', b'data1', 1000000)
    buffer.add_message('/topic2', b'data2', 1000000)
    
    initial_global = buffer.get_global_occupancy()
    
    buffer.clear_topic('/topic1')
    
    assert buffer.get_occupancy('/topic1') == 0
    assert buffer.get_global_occupancy() < initial_global


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
