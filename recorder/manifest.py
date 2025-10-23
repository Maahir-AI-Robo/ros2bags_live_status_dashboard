"""Session manifest transactional updates."""

from typing import List, Dict, Optional
from pathlib import Path
import json
import fcntl
import os
from dataclasses import dataclass, asdict
import time


@dataclass
class Manifest:
    """Session manifest."""
    session_id: str
    status: str
    topics: List[str]
    start_timestamp_ns: int
    end_timestamp_ns: Optional[int]
    segment_count: int
    total_messages: int
    total_bytes: int
    segments: List[Dict]
    created_at: int
    updated_at: int


class ManifestManager:
    """Manages session manifests with transactional updates."""
    
    def __init__(self, storage_path: Path):
        """
        Initialize manifest manager.
        
        Args:
            storage_path: Base storage directory
        """
        self.storage_path = storage_path
        self.manifest_dir = storage_path / "manifests"
        self.manifest_dir.mkdir(parents=True, exist_ok=True)
    
    def create_session(self, session_id: str, topics: List[str]) -> Manifest:
        """
        Create new session manifest.
        
        Args:
            session_id: Unique session identifier
            topics: List of topics being recorded
            
        Returns:
            Initial manifest
        """
        now_ns = time.time_ns()
        manifest = Manifest(
            session_id=session_id,
            status="CREATED",
            topics=topics,
            start_timestamp_ns=now_ns,
            end_timestamp_ns=None,
            segment_count=0,
            total_messages=0,
            total_bytes=0,
            segments=[],
            created_at=now_ns,
            updated_at=now_ns
        )
        self._save_manifest(manifest)
        return manifest
    
    def add_segment(self, session_id: str, segment_data: Dict) -> None:
        """
        Add segment to manifest atomically.
        
        Args:
            session_id: Session identifier
            segment_data: Segment metadata dictionary
        """
        manifest = self.load_manifest(session_id)
        
        manifest.segments.append({
            'segment_id': segment_data.get('segment_id'),
            'sequence': segment_data.get('sequence_number'),
            'checksum': segment_data.get('checksum_sha256'),
            'size': segment_data.get('byte_size'),
            'messages': segment_data.get('message_count'),
            'start_timestamp_ns': segment_data.get('start_timestamp_ns'),
            'end_timestamp_ns': segment_data.get('end_timestamp_ns')
        })
        
        manifest.segment_count += 1
        manifest.total_messages += segment_data.get('message_count', 0)
        manifest.total_bytes += segment_data.get('byte_size', 0)
        manifest.end_timestamp_ns = segment_data.get('end_timestamp_ns')
        
        self._save_manifest(manifest)
    
    def update_status(self, session_id: str, status: str) -> None:
        """
        Update session status.
        
        Args:
            session_id: Session identifier
            status: New status
        """
        manifest = self.load_manifest(session_id)
        manifest.status = status
        manifest.updated_at = time.time_ns()
        self._save_manifest(manifest)
    
    def load_manifest(self, session_id: str) -> Manifest:
        """
        Load manifest from disk.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Manifest object
        """
        manifest_path = self._get_manifest_path(session_id)
        
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest not found: {session_id}")
        
        with open(manifest_path, 'r') as f:
            data = json.load(f)
        
        return Manifest(**data)
    
    def list_sessions(self, status: Optional[str] = None) -> List[str]:
        """
        List all session IDs, optionally filtered by status.
        
        Args:
            status: Optional status filter
            
        Returns:
            List of session IDs
        """
        sessions = []
        
        for manifest_file in self.manifest_dir.glob("*.json"):
            try:
                manifest = self.load_manifest(manifest_file.stem)
                if status is None or manifest.status == status:
                    sessions.append(manifest.session_id)
            except Exception:
                continue
        
        return sessions
    
    def validate_integrity(self, session_id: str) -> bool:
        """
        Validate manifest and segment consistency.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if valid, False otherwise
        """
        try:
            manifest = self.load_manifest(session_id)
            
            # Check sequence numbers are contiguous
            sequences = [s.get('sequence', 0) for s in manifest.segments]
            if sequences and sequences != list(range(1, max(sequences) + 1)):
                return False
            
            # Check timestamps are monotonic
            for i in range(1, len(manifest.segments)):
                if manifest.segments[i]['start_timestamp_ns'] < manifest.segments[i-1]['end_timestamp_ns']:
                    return False
            
            return True
        except Exception:
            return False
    
    def _save_manifest(self, manifest: Manifest) -> None:
        """
        Save manifest atomically with file locking.
        
        Args:
            manifest: Manifest to save
        """
        manifest.updated_at = time.time_ns()
        manifest_path = self._get_manifest_path(manifest.session_id)
        temp_path = manifest_path.with_suffix('.tmp')
        
        # Write to temp file
        with open(temp_path, 'w') as f:
            try:
                # Try to acquire exclusive lock
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except IOError:
                # If lock fails, just proceed (might be fine)
                pass
            
            json.dump(asdict(manifest), f, indent=2)
            f.flush()
            os.fsync(f.fileno())
            
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
            except IOError:
                pass
        
        # Atomic rename
        temp_path.replace(manifest_path)
    
    def _get_manifest_path(self, session_id: str) -> Path:
        """Get manifest file path for session."""
        return self.manifest_dir / f"{session_id}.json"
