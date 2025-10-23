"""
Edge Server API Client

Provides async client for communicating with the ROS2 Edge Server.
Handles REST API calls and WebSocket events.
"""

import logging
import requests
from typing import Optional, Dict, Any
import json

logger = logging.getLogger(__name__)


class EdgeServerClient:
    """Client for Edge Server API"""
    
    def __init__(self, base_url="http://localhost:8080"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def health_check(self) -> Dict[str, Any]:
        """Check server health"""
        
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.json()
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_sessions(self) -> list:
        """Get all recording sessions"""
        
        try:
            response = self.session.get(f"{self.base_url}/api/v1/sessions")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get sessions: {e}")
            return []
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get specific session details"""
        
        try:
            response = self.session.get(f"{self.base_url}/api/v1/sessions/{session_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {e}")
            return None
    
    def recorder_control(self, action: str, session_id: str) -> Dict[str, Any]:
        """Control recorder (START, STOP, PAUSE, RESUME)"""
        
        try:
            payload = {
                "action": action,
                "session_id": session_id
            }
            response = self.session.post(
                f"{self.base_url}/api/v1/recorder/control",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Recorder control failed: {e}")
            return {"success": False, "error": str(e)}
    
    def trigger_sync(self, session_id: Optional[str] = None, force: bool = False) -> Dict[str, Any]:
        """Trigger cloud sync"""
        
        try:
            payload = {}
            if session_id:
                payload["session_id"] = session_id
            if force:
                payload["force"] = True
            
            response = self.session.post(
                f"{self.base_url}/api/v1/sync/trigger",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Sync trigger failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_sync_queue(self) -> list:
        """Get sync queue"""
        
        try:
            response = self.session.get(f"{self.base_url}/api/v1/sync/queue")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to get sync queue: {e}")
            return []
    
    def close(self):
        """Close session"""
        
        self.session.close()
