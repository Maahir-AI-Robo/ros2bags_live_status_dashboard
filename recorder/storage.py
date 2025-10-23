"""Atomic segment writing to disk with compression and encryption."""

from typing import Dict, List
from pathlib import Path
import hashlib
import tempfile
import os
import json
from dataclasses import dataclass, asdict
import time
from .buffer import Message


@dataclass
class Segment:
    """Segment metadata."""
    segment_id: str
    session_id: str
    sequence_number: int
    start_timestamp_ns: int
    end_timestamp_ns: int
    message_count: int
    byte_size: int
    checksum_sha256: str
    file_path: str
    topics: List[str]


class SegmentWriter:
    """Atomic segment writer with compression and encryption."""
    
    def __init__(self, config=None, compression=None):
        """
        Initialize segment writer.
        
        Args:
            config: Storage configuration (Path, Dict, or StorageConfig object)
            compression: Compression type (optional, for backwards compatibility)
        """
        # Handle different input types
        if config is None:
            config = {}
        
        if isinstance(config, Path):
            # Called with (path, compression) signature
            self.storage_path = config
            self.compression = compression or 'none'
            self.config = {
                'local_path': str(config),
                'compression': compression or 'none',
                'encryption_enabled': False
            }
        elif isinstance(config, dict):
            # It's a dict
            self.storage_path = Path(config.get('local_path', '/tmp/recordings'))
            self.compression = config.get('compression', 'none')
            self.encryption_enabled = config.get('encryption_enabled', False)
            self.config = config
        else:
            # Try to treat as StorageConfig object with attributes
            try:
                self.storage_path = Path(config.local_path)  # type: ignore
                self.compression = config.compression  # type: ignore
                self.encryption_enabled = config.encryption_enabled  # type: ignore
                self.config = config
            except (AttributeError, TypeError):
                # Fall back to empty config
                self.storage_path = Path('/tmp/recordings')
                self.compression = 'none'
                self.encryption_enabled = False
                self.config = {}
        
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.aesgcm = None
        
        # Handle encryption if needed
        if hasattr(self, 'encryption_enabled') and self.encryption_enabled:
            self._init_encryption()
        elif not hasattr(self, 'encryption_enabled'):
            self.encryption_enabled = False
    
    def write_segment(
        self,
        session_id: str,
        sequence: int,
        messages: Dict[str, List[Message]]
    ) -> Segment:
        """
        Write segment atomically to disk.
        
        Args:
            session_id: Session identifier
            sequence: Segment sequence number
            messages: Dictionary of topic -> messages
            
        Returns:
            Segment metadata
        """
        import uuid
        
        segment_id = str(uuid.uuid4())
        session_dir = self.storage_path / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        # Get timestamp range
        all_timestamps = []
        topic_list = []
        message_count = 0
        
        for topic, msgs in messages.items():
            if msgs:
                topic_list.append(topic)
                for msg in msgs:
                    all_timestamps.append(msg.timestamp_ns)
                message_count += len(msgs)
        
        start_ts = min(all_timestamps) if all_timestamps else time.time_ns()
        end_ts = max(all_timestamps) if all_timestamps else time.time_ns()
        
        # Serialize messages
        segment_data = self._serialize_messages(messages, topic_list, start_ts, end_ts)
        
        # Compress if enabled
        if self.compression != 'none':
            segment_data = self._compress(segment_data)
        
        # Encrypt if enabled
        if self.encryption_enabled:
            segment_data = self._encrypt(segment_data)
        
        # Calculate checksum
        checksum = self._calculate_checksum(segment_data)
        
        # Atomic write
        final_path = session_dir / f"segment-{sequence:06d}.bin"
        self._atomic_write(final_path, segment_data)
        
        return Segment(
            segment_id=segment_id,
            session_id=session_id,
            sequence_number=sequence,
            start_timestamp_ns=start_ts,
            end_timestamp_ns=end_ts,
            message_count=message_count,
            byte_size=len(segment_data),
            checksum_sha256=checksum,
            file_path=str(final_path),
            topics=topic_list
        )
    
    def _serialize_messages(
        self,
        messages: Dict[str, List[Message]],
        topic_list: List[str],
        start_ts: int,
        end_ts: int
    ) -> bytes:
        """Serialize messages into binary format."""
        # Simple serialization: JSON header + binary messages
        header = {
            'version': '1.0',
            'topics': topic_list,
            'start_timestamp_ns': start_ts,
            'end_timestamp_ns': end_ts,
            'message_count': sum(len(msgs) for msgs in messages.values())
        }
        
        header_bytes = json.dumps(header).encode('utf-8')
        header_len = len(header_bytes).to_bytes(4, 'big')
        
        # Concatenate header + all message data
        data = header_len + header_bytes
        
        for topic, msgs in messages.items():
            for msg in msgs:
                # Topic ID (2 bytes) + data length (4 bytes) + timestamp (8 bytes) + data
                topic_id = topic_list.index(topic).to_bytes(2, 'big')
                data_len = len(msg.data).to_bytes(4, 'big')
                timestamp = msg.timestamp_ns.to_bytes(8, 'big')
                data += topic_id + data_len + timestamp + msg.data
        
        return data
    
    def _atomic_write(self, path: Path, data: bytes) -> None:
        """
        Write file atomically using temp file + rename.
        
        Args:
            path: Final file path
            data: Data to write
        """
        temp_path = path.parent / f".{path.name}.tmp"
        
        with open(temp_path, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        
        # Atomic rename
        temp_path.replace(path)
    
    def _calculate_checksum(self, data: bytes) -> str:
        """Calculate SHA-256 checksum."""
        return hashlib.sha256(data).hexdigest()
    
    def _compress(self, data: bytes) -> bytes:
        """Compress data using configured algorithm."""
        if self.compression == 'zstd':
            try:
                import zstandard as zstd
                cctx = zstd.ZstdCompressor(level=self.config.get('compression_level', 3))
                return cctx.compress(data)
            except ImportError:
                print("Warning: zstandard not installed, skipping compression")
                return data
        elif self.compression == 'lz4':
            try:
                import lz4.frame
                return lz4.frame.compress(data)
            except ImportError:
                print("Warning: lz4 not installed, skipping compression")
                return data
        
        return data
    
    def _encrypt(self, data: bytes) -> bytes:
        """Encrypt data using AES-256-GCM."""
        if not self.encryption_enabled or not self.aesgcm:
            return data
        
        nonce = os.urandom(12)
        ciphertext = self.aesgcm.encrypt(nonce, data, None)
        return nonce + ciphertext
    
    def _init_encryption(self) -> None:
        """Initialize encryption key."""
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            
            key_source = self.config.get('key_source', 'env')
            key = None
            
            if key_source == 'env':
                key_hex = os.getenv(self.config.get('key_env_var', 'RECORDER_ENCRYPTION_KEY'))
                if key_hex:
                    key = bytes.fromhex(key_hex)
            elif key_source == 'file':
                key_file = self.config.get('key_file_path')
                if key_file:
                    key_path = Path(key_file)
                    if key_path.exists():
                        key = key_path.read_bytes()
            
            if key and len(key) == 32:  # 256-bit key
                self.aesgcm = AESGCM(key)
            else:
                print("Warning: Invalid encryption key, encryption disabled")
                self.encryption_enabled = False
        except ImportError:
            print("Warning: cryptography not installed, encryption disabled")
            self.encryption_enabled = False
