"""Unit tests for manifest manager."""

import pytest
import sys
import tempfile
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from recorder.manifest import ManifestManager


def test_create_session():
    """Test creating a session manifest."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ManifestManager(Path(tmpdir))
        
        manifest = manager.create_session('session-123', ['/topic1', '/topic2'])
        
        assert manifest.session_id == 'session-123'
        assert manifest.topics == ['/topic1', '/topic2']
        assert manifest.status == 'CREATED'
        assert manifest.segment_count == 0


def test_load_manifest():
    """Test loading a manifest."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ManifestManager(Path(tmpdir))
        
        # Create and save
        manifest1 = manager.create_session('session-456', ['/camera'])
        
        # Load
        manifest2 = manager.load_manifest('session-456')
        
        assert manifest1.session_id == manifest2.session_id
        assert manifest1.topics == manifest2.topics


def test_update_status():
    """Test updating session status."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ManifestManager(Path(tmpdir))
        
        manager.create_session('session-789', ['/lidar'])
        manager.update_status('session-789', 'RECORDING')
        
        manifest = manager.load_manifest('session-789')
        assert manifest.status == 'RECORDING'


def test_add_segment():
    """Test adding segments to manifest."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ManifestManager(Path(tmpdir))
        
        manager.create_session('session-001', ['/topic1'])
        
        segment_data = {
            'segment_id': 'seg-001',
            'sequence_number': 1,
            'byte_size': 1024,
            'message_count': 100,
            'checksum_sha256': 'abc123',
            'start_timestamp_ns': 1000000000,
            'end_timestamp_ns': 1000010000
        }
        
        manager.add_segment('session-001', segment_data)
        
        manifest = manager.load_manifest('session-001')
        assert len(manifest.segments) == 1
        assert manifest.segment_count == 1
        assert manifest.total_messages == 100
        assert manifest.total_bytes == 1024


def test_list_sessions():
    """Test listing sessions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = ManifestManager(Path(tmpdir))
        
        manager.create_session('session-1', ['/topic1'])
        manager.create_session('session-2', ['/topic2'])
        
        sessions = manager.list_sessions()
        
        assert len(sessions) == 2
        assert 'session-1' in sessions
        assert 'session-2' in sessions


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
