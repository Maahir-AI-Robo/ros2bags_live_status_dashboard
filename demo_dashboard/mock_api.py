"""
Mock API Client for Demo

Returns pre-generated demo data instead of calling real API.
Simulates network delays for realistic experience.
"""

import time
import random
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class MockAPIClient:
    """Mock API client for demo mode"""
    
    def __init__(self, demo_data: Dict[str, Any], enable_delays: bool = True):
        self.demo_data = demo_data
        self.enable_delays = enable_delays
        self.call_count = 0
        self.current_session = None
    
    def _simulate_delay(self, min_ms: int = 50, max_ms: int = 200):
        """Simulate network latency"""
        
        if self.enable_delays:
            delay = random.uniform(min_ms, max_ms) / 1000
            time.sleep(delay)
    
    def health_check(self) -> Dict[str, Any]:
        """Check server health"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return {
            "status": "ok",
            "version": "1.0.0",
            "uptime_seconds": random.randint(1000, 86400),
            "message": "Server is healthy"
        }
    
    def get_sessions(self) -> List[Dict[str, Any]]:
        """Get all recording sessions"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["sessions"]
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get specific session"""
        
        self._simulate_delay()
        self.call_count += 1
        
        self.current_session = session_id
        
        for session in self.demo_data["sessions"]:
            if session["session_id"] == session_id:
                session["segments"] = self.demo_data["segments"].get(session_id, [])
                return session
        
        return None
    
    def recorder_control(self, action: str, session_id: str) -> Dict[str, Any]:
        """Control recorder"""
        
        self._simulate_delay()
        self.call_count += 1
        
        actions = ["START", "STOP", "PAUSE", "RESUME"]
        
        if action not in actions:
            return {"success": False, "error": f"Unknown action: {action}"}
        
        # Update session status
        for session in self.demo_data["sessions"]:
            if session["session_id"] == session_id:
                if action == "START":
                    session["status"] = "recording"
                elif action == "STOP":
                    session["status"] = "stopped"
                elif action == "PAUSE":
                    session["status"] = "paused"
                elif action == "RESUME":
                    session["status"] = "recording"
                
                return {
                    "success": True,
                    "action": action,
                    "session_id": session_id,
                    "new_status": session["status"],
                    "message": f"Session {action.lower()} successful"
                }
        
        return {"success": False, "error": "Session not found"}
    
    def trigger_sync(self, session_id: Optional[str] = None, force: bool = False) -> Dict[str, Any]:
        """Trigger cloud sync"""
        
        self._simulate_delay(100, 300)
        self.call_count += 1
        
        segments_count = 0
        if session_id:
            segments_count = len(self.demo_data["segments"].get(session_id, []))
        else:
            for segs in self.demo_data["segments"].values():
                segments_count += len(segs)
        
        return {
            "success": True,
            "message": "Sync triggered successfully",
            "segments_queued": segments_count,
            "estimated_time_seconds": random.randint(30, 300),
            "force": force
        }
    
    def get_sync_queue(self) -> List[Dict[str, Any]]:
        """Get sync queue"""
        
        self._simulate_delay()
        self.call_count += 1
        
        queue = []
        total_segments = sum(len(segs) for segs in self.demo_data["segments"].values())
        
        for i in range(min(5, total_segments)):
            queue.append({
                "segment_id": f"seg_{i:03d}",
                "session_id": self.current_session or "demo-session-1",
                "size_bytes": random.randint(50_000_000, 500_000_000),
                "progress_percent": random.randint(0, 100),
                "status": random.choice(["pending", "uploading", "retrying"])
            })
        
        return queue
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["metrics_history"]
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """Get system alerts"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["alerts"]
    
    def get_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get event logs"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["logs"][:limit]
    
    def get_topic_metrics(self) -> Dict[str, Any]:
        """Get per-topic metrics"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["topic_metrics"]
    
    def get_resource_stats(self) -> Dict[str, Any]:
        """Get system resource statistics"""
        
        self._simulate_delay()
        self.call_count += 1
        
        return self.demo_data["resources"]
    
    def get_topics(self) -> List[Dict[str, Any]]:
        """Get topic list with metrics"""
        
        self._simulate_delay()
        self.call_count += 1
        
        topics = []
        topic_names = [
            "/camera/image_raw",
            "/camera/camera_info",
            "/lidar/points",
            "/imu/data",
            "/odometry/local",
            "/gps/fix",
            "/radar/objects",
            "/ultrasonic/front"
        ]
        
        for topic_name in topic_names:
            topics.append({
                'name': topic_name,
                'type': 'sensor_msgs/Image' if 'camera' in topic_name else 'sensor_msgs/PointCloud2',
                'message_rate': random.uniform(10, 100),
                'data_rate': random.uniform(0.5, 50.0),
                'status': random.choice(['active', 'idle', 'paused']),
                'message_count': random.randint(100, 10000),
                'total_bytes': random.randint(1_000_000, 500_000_000),
            })
        
        return topics
    
    def close(self):
        """Close connection"""
        
        logger.info(f"Mock API client closed after {self.call_count} calls")
