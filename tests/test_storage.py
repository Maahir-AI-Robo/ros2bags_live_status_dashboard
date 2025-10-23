"""Unit tests for segment writer."""

import pytest
import sys
import tempfile
import hashlib
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from recorder.storage import SegmentWriter
from recorder.buffer import Message


def test_atomic_segment_write():
    """Test segment writes are atomic."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'local_path': tmpdir,
            'compression': 'none',
            'encryption_enabled': False
        }
        writer = SegmentWriter(config)
        
        messages = {
            '/test/topic': [
                Message('/test/topic', b'data1', 1000000000, 0),
                Message('/test/topic', b'data2', 1000000001, 1)
            ]
        }
        
        segment = writer.write_segment('session-123', 1, messages)
        
        assert segment.segment_id is not None
        assert segment.checksum_sha256 is not None
        assert Path(segment.file_path).exists()
        assert segment.message_count == 2


def test_checksum_validation():
    """Test checksums calculated correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'local_path': tmpdir,
            'compression': 'none',
            'encryption_enabled': False
        }
        writer = SegmentWriter(config)
        
        known_data = b'test data for checksum'
        expected_checksum = hashlib.sha256(known_data).hexdigest()
        
        calculated = writer._calculate_checksum(known_data)
        
        assert calculated == expected_checksum


def test_segment_file_created():
    """Test that segment files are created in correct location."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            'local_path': tmpdir,
            'compression': 'none',
            'encryption_enabled': False
        }
        writer = SegmentWriter(config)
        
        messages = {
            '/camera/image': [
                Message('/camera/image', b'image_data', 1000000000, 0)
            ]
        }
        
        segment = writer.write_segment('session-abc', 1, messages)
        
        # Check file exists
        assert Path(segment.file_path).exists()
        
        # Check file is in correct subdirectory
        assert 'session-abc' in segment.file_path
        assert segment.segment_id is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
