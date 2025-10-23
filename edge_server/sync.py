"""Sync Engine - Chunked uploader with resume capability."""

import asyncio
import aiohttp
import os
from pathlib import Path
from typing import Optional, Dict
from dataclasses import dataclass


@dataclass
class UploadResult:
    """Result of upload operation."""
    success: bool
    uploaded_bytes: int
    error: Optional[str] = None


class ChunkedUploader:
    """Handles resumable chunked uploads to cloud."""
    
    def __init__(self, config: Dict):
        """
        Initialize chunked uploader.
        
        Args:
            config: Upload configuration
        """
        self.config = config
        self.chunk_size = config.get('chunk_size_mb', 10) * 1024 * 1024
        self.endpoint = config.get('endpoint', 'https://cloud.example.com')
        self.timeout = aiohttp.ClientTimeout(total=config.get('timeout_seconds', 300))
        self.auth_token = self._get_auth_token()
    
    async def upload(
        self,
        segment_id: str,
        file_path: Path,
        session_id: str,
        checksum: str,
        resume_from: int = 0
    ) -> UploadResult:
        """
        Upload segment with resume capability.
        
        Args:
            segment_id: Segment identifier
            file_path: Path to segment file
            session_id: Session identifier
            checksum: Expected checksum
            resume_from: Byte offset to resume from
            
        Returns:
            UploadResult with status
        """
        total_size = file_path.stat().st_size
        uploaded_bytes = resume_from
        
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                # Query remote state if resuming
                if resume_from == 0:
                    remote_bytes = await self._get_remote_state(session, segment_id)
                    if remote_bytes:
                        uploaded_bytes = remote_bytes
                
                # Upload chunks
                for chunk_data, offset in self._create_chunks(file_path, uploaded_bytes):
                    success = await self._upload_chunk(
                        session,
                        segment_id,
                        session_id,
                        chunk_data,
                        offset,
                        total_size,
                        checksum
                    )
                    if not success:
                        return UploadResult(
                            success=False,
                            uploaded_bytes=offset,
                            error="Chunk upload failed"
                        )
                    uploaded_bytes = offset + len(chunk_data)
                
                # Verify complete upload
                if await self._verify_upload(session, segment_id, checksum):
                    return UploadResult(success=True, uploaded_bytes=total_size)
                else:
                    return UploadResult(
                        success=False,
                        uploaded_bytes=uploaded_bytes,
                        error="Checksum verification failed"
                    )
        except asyncio.TimeoutError:
            return UploadResult(
                success=False,
                uploaded_bytes=uploaded_bytes,
                error="Upload timeout"
            )
        except Exception as e:
            return UploadResult(
                success=False,
                uploaded_bytes=uploaded_bytes,
                error=str(e)
            )
    
    def _create_chunks(self, file_path: Path, start_offset: int):
        """
        Generate chunks from file starting at offset.
        
        Args:
            file_path: Path to file
            start_offset: Starting byte offset
            
        Yields:
            Tuples of (chunk_data, offset)
        """
        with open(file_path, 'rb') as f:
            f.seek(start_offset)
            offset = start_offset
            while True:
                chunk = f.read(self.chunk_size)
                if not chunk:
                    break
                yield chunk, offset
                offset += len(chunk)
    
    async def _upload_chunk(
        self,
        session: aiohttp.ClientSession,
        segment_id: str,
        session_id: str,
        chunk: bytes,
        offset: int,
        total_size: int,
        checksum: str
    ) -> bool:
        """Upload single chunk."""
        url = f"{self.endpoint}/api/v1/segments/upload"
        headers = {
            "Content-Range": f"bytes {offset}-{offset+len(chunk)-1}/{total_size}",
            "X-Session-ID": session_id,
            "X-Segment-ID": segment_id,
            "X-Checksum-SHA256": checksum,
            "Authorization": f"Bearer {self.auth_token}" if self.auth_token else "",
            "Content-Type": "application/octet-stream"
        }
        
        try:
            async with session.post(url, data=chunk, headers=headers) as response:
                return response.status in [200, 206]
        except Exception:
            return False
    
    async def _get_remote_state(
        self,
        session: aiohttp.ClientSession,
        segment_id: str
    ) -> Optional[int]:
        """Query remote server for upload state."""
        url = f"{self.endpoint}/api/v1/segments/{segment_id}/status"
        headers = {"Authorization": f"Bearer {self.auth_token}" if self.auth_token else ""}
        
        try:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('received_bytes', 0)
        except Exception:
            pass
        return None
    
    async def _verify_upload(
        self,
        session: aiohttp.ClientSession,
        segment_id: str,
        expected_checksum: str
    ) -> bool:
        """Verify uploaded segment checksum."""
        url = f"{self.endpoint}/api/v1/segments/{segment_id}/verify"
        headers = {"Authorization": f"Bearer {self.auth_token}" if self.auth_token else ""}
        
        try:
            async with session.post(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('checksum_verified', False)
        except Exception:
            pass
        return False
    
    def _get_auth_token(self) -> Optional[str]:
        """Get authentication token from config."""
        auth_env = self.config.get('auth_token_env')
        if auth_env:
            return os.getenv(auth_env)
        return None


class DeduplicationEngine:
    """Hash-based deduplication of segments."""
    
    def __init__(self, db_path: Path):
        """Initialize deduplication engine."""
        self.db_path = db_path
        self.hash_cache = {}
    
    def is_duplicate(self, segment_hash: str) -> bool:
        """Check if segment already exists."""
        return segment_hash in self.hash_cache
    
    def register_segment(self, segment_hash: str, segment_id: str) -> None:
        """Register a segment hash."""
        self.hash_cache[segment_hash] = segment_id
    
    def get_duplicate_id(self, segment_hash: str) -> Optional[str]:
        """Get ID of duplicate segment."""
        return self.hash_cache.get(segment_hash)


class SyncEngine:
    """Main sync orchestrator."""
    
    def __init__(self, config: Dict):
        """Initialize sync engine."""
        self.config = config
        self.uploader = ChunkedUploader(config.get('cloud', {}))
        self.dedup = DeduplicationEngine(Path(config.get('db_path', '/tmp/dedup.db')))
        self.retry_queue = []
        self.active_uploads = {}
    
    async def sync_segment(self, segment_id: str, file_path: str, session_id: str, checksum: str) -> bool:
        """Sync a segment to cloud."""
        file_path_obj = Path(file_path)
        
        # Check for duplicate
        if self.dedup.is_duplicate(checksum):
            print(f"Segment {segment_id} is duplicate of {self.dedup.get_duplicate_id(checksum)}")
            return True  # Skip upload
        
        # Attempt upload
        result = await self.uploader.upload(
            segment_id,
            file_path_obj,
            session_id,
            checksum
        )
        
        if result.success:
            self.dedup.register_segment(checksum, segment_id)
            print(f"Successfully synced segment {segment_id}")
            return True
        else:
            print(f"Failed to sync {segment_id}: {result.error}")
            # Queue for retry
            self.retry_queue.append({
                'segment_id': segment_id,
                'file_path': str(file_path_obj),
                'session_id': session_id,
                'checksum': checksum,
                'attempt': 1
            })
            return False
    
    async def retry_failed_uploads(self) -> None:
        """Retry failed uploads with exponential backoff."""
        while self.retry_queue:
            job = self.retry_queue.pop(0)
            attempt = job['attempt']
            
            # Exponential backoff: 60s * 2^(attempt-1), max 3600s
            wait_time = min(60 * (2 ** (attempt - 1)), 3600)
            print(f"Retrying {job['segment_id']} after {wait_time}s (attempt {attempt})")
            
            await asyncio.sleep(wait_time)
            
            result = await self.uploader.upload(
                job['segment_id'],
                Path(job['file_path']),
                job['session_id'],
                job['checksum'],
                resume_from=0
            )
            
            if not result.success:
                if attempt < 10:  # Max 10 attempts
                    job['attempt'] = attempt + 1
                    self.retry_queue.append(job)
                else:
                    print(f"Max retries exceeded for {job['segment_id']}")
