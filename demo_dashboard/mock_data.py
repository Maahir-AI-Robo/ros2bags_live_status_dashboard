"""
Demo Data Generator

Generates realistic mock data for all dashboard components:
- Recording sessions with metrics
- Real-time metrics updates
- Alert events
- Log entries
- Segment data
"""

import random
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json


class DemoDataGenerator:
    """Generate realistic demo data for dashboard"""
    
    def __init__(self):
        self.session_ids = ["demo-session-1", "demo-session-2", "demo-session-3"]
        self.topics = [
            "/camera/image_raw",
            "/camera/camera_info",
            "/lidar/points",
            "/imu/data",
            "/odometry/local",
            "/gps/fix",
            "/radar/objects",
            "/ultrasonic/front"
        ]
        self.time_start = datetime.now() - timedelta(minutes=10)
        self.alert_counter = 0
    
    def generate_sessions(self) -> List[Dict[str, Any]]:
        """Generate recording sessions"""
        
        sessions = []
        statuses = ["recording", "paused", "stopped"]
        
        for i, session_id in enumerate(self.session_ids):
            status = statuses[i % len(statuses)]
            
            sessions.append({
                "session_id": session_id,
                "status": status,
                "duration_seconds": random.randint(30, 600),
                "created_at": (self.time_start + timedelta(minutes=i*5)).isoformat(),
                "topics_count": len(self.topics),
                "segments": random.randint(1, 15),
                "data_size_bytes": random.randint(100_000_000, 5_000_000_000),
                "metrics": self.generate_metrics(),
                "uploaded_bytes": random.randint(50_000_000, 3_000_000_000)
            })
        
        return sessions
    
    def generate_metrics(self) -> Dict[str, float]:
        """Generate realistic metrics"""
        
        return {
            "message_rate_hz": round(random.uniform(50, 500), 2),
            "throughput_mbps": round(random.uniform(1.5, 50.0), 2),
            "buffer_occupancy_pct": round(random.uniform(10, 85), 1),
            "upload_speed_mbps": round(random.uniform(0.5, 100.0), 2),
            "cpu_percent": round(random.uniform(5, 75), 1),
            "memory_percent": round(random.uniform(10, 60), 1),
            "disk_io_mbps": round(random.uniform(2, 80), 2),
            "network_latency_ms": round(random.uniform(5, 100), 1),
            "packet_loss_percent": round(random.uniform(0, 2), 2)
        }
    
    def generate_metrics_history(self, duration_minutes: int = 5, interval_seconds: int = 1) -> Dict[str, List[float]]:
        """Generate time-series metrics for charts"""
        
        points = int((duration_minutes * 60) / interval_seconds)
        
        # Generate realistic sine-wave-like patterns
        base_rate = 250
        base_throughput = 15.0
        base_buffer = 45.0
        base_upload = 25.0
        
        history = {
            "timestamps": list(range(points)),
            "message_rate": [],
            "throughput": [],
            "buffer_occupancy": [],
            "upload_speed": []
        }
        
        for i in range(points):
            t = i / points
            
            # Add sine wave patterns with noise
            rate = base_rate + 100 * math.sin(2 * math.pi * t) + random.uniform(-20, 20)
            throughput = base_throughput + 8 * math.sin(2 * math.pi * t + 1) + random.uniform(-1, 1)
            buffer = base_buffer + 15 * math.sin(2 * math.pi * t + 2) + random.uniform(-5, 5)
            upload = base_upload + 20 * math.sin(2 * math.pi * t + 3) + random.uniform(-2, 2)
            
            history["message_rate"].append(max(0, rate))
            history["throughput"].append(max(0, throughput))
            history["buffer_occupancy"].append(min(100, max(0, buffer)))
            history["upload_speed"].append(max(0, upload))
        
        return history
    
    def generate_alerts(self) -> List[Dict[str, Any]]:
        """Generate alert events"""
        
        alert_types = [
            ("error", "Buffer overflow detected on /lidar/points"),
            ("error", "Disk space critically low (2% remaining)"),
            ("warning", "High CPU usage: 92%"),
            ("warning", "Network latency high: 156ms"),
            ("warning", "Upload retry count exceeded limit"),
            ("info", "Cloud sync started"),
            ("info", "New topic discovered: /velodyne/points"),
            ("info", "Segment 5 uploaded successfully"),
            ("warning", "Message drop rate: 2.3%"),
            ("error", "Connection lost to edge server"),
            ("warning", "Memory usage at 78%"),
            ("info", "Compression enabled for /camera/image_raw")
        ]
        
        alerts = []
        now = datetime.now()
        
        for i, (severity, message) in enumerate(alert_types):
            timestamp = now - timedelta(seconds=random.randint(0, 300))
            
            alerts.append({
                "id": f"alert-{i}",
                "type": severity,
                "message": message,
                "timestamp": timestamp.isoformat(),
                "source": random.choice(["recorder", "edge_server", "sync_engine"]),
                "session_id": random.choice(self.session_ids),
                "resolved": random.choice([True, False]) if severity != "error" else False
            })
        
        return sorted(alerts, key=lambda x: x["timestamp"], reverse=True)
    
    def generate_logs(self) -> List[Dict[str, Any]]:
        """Generate event log entries"""
        
        log_sources = ["UI", "Recorder", "EdgeServer", "Sync", "Config", "API"]
        log_messages = [
            "Recording session started",
            "Topic discovered: /camera/image_raw",
            "Buffer flush triggered",
            "Segment written: seg_001.bin (45.2 MB)",
            "Manifest updated",
            "Cloud sync initiated",
            "Upload progress: 42%",
            "Chunk verified: SHA256 match",
            "Retry attempt 1/3 for segment 3",
            "Theme changed to dark",
            "Configuration reloaded",
            "Connection established to server",
            "Metrics updated",
            "Alert: High CPU usage",
            "Health check passed",
            "Recording paused",
            "Recording resumed",
            "Session exported to rosbag2",
            "Plugin loaded: anomaly_detector",
            "Data backup completed"
        ]
        
        logs = []
        now = datetime.now()
        
        for i in range(50):
            timestamp = now - timedelta(seconds=random.randint(0, 600))
            level = random.choices(
                ["info", "warning", "error"],
                weights=[0.7, 0.2, 0.1]
            )[0]
            
            logs.append({
                "timestamp": timestamp.isoformat(),
                "source": random.choice(log_sources),
                "message": random.choice(log_messages),
                "level": level
            })
        
        return sorted(logs, key=lambda x: x["timestamp"], reverse=True)
    
    def generate_segments(self, session_id: str) -> List[Dict[str, Any]]:
        """Generate segment data"""
        
        segments = []
        segment_time = self.time_start
        
        for i in range(random.randint(3, 10)):
            start_time = segment_time.timestamp()
            end_time = (segment_time + timedelta(seconds=random.randint(30, 120))).timestamp()
            size_bytes = random.randint(50_000_000, 500_000_000)
            uploaded = random.choice([True, False, False])  # 33% uploaded
            
            segments.append({
                "segment_id": f"seg_{i:03d}",
                "start_time": start_time,
                "end_time": end_time,
                "duration_seconds": end_time - start_time,
                "size_bytes": size_bytes,
                "size_mb": round(size_bytes / (1024*1024), 2),
                "topic_count": len(self.topics),
                "message_count": random.randint(1000, 10000),
                "uploaded": uploaded,
                "upload_progress": 100.0 if uploaded else random.uniform(0, 95),
                "checksum": f"sha256_{i:08x}",
                "compression": "zstd"
            })
            
            segment_time = datetime.fromtimestamp(end_time)
        
        return segments
    
    def generate_topic_metrics(self) -> Dict[str, Dict[str, Any]]:
        """Generate per-topic metrics"""
        
        topic_metrics = {}
        
        for topic in self.topics:
            topic_metrics[topic] = {
                "message_count": random.randint(1000, 100000),
                "message_rate_hz": round(random.uniform(10, 200), 2),
                "average_latency_ms": round(random.uniform(1, 50), 2),
                "jitter_ms": round(random.uniform(0.1, 10), 2),
                "drop_rate_percent": round(random.uniform(0, 3), 2),
                "size_bytes": random.randint(1_000_000, 500_000_000),
                "compression_ratio": round(random.uniform(1.2, 8.0), 2)
            }
        
        return topic_metrics
    
    def generate_resource_stats(self) -> Dict[str, Any]:
        """Generate system resource statistics"""
        
        return {
            "timestamp": datetime.now().isoformat(),
            "cpu": {
                "percent": round(random.uniform(5, 80), 1),
                "cores": 8,
                "processes": {
                    "recorder": round(random.uniform(10, 40), 1),
                    "edge_server": round(random.uniform(5, 25), 1),
                    "dashboard": round(random.uniform(3, 15), 1)
                }
            },
            "memory": {
                "percent": round(random.uniform(15, 65), 1),
                "total_gb": 16,
                "used_gb": round(random.uniform(2, 10), 2),
                "available_gb": round(random.uniform(6, 14), 2)
            },
            "disk": {
                "total_gb": 500,
                "used_gb": random.randint(50, 300),
                "available_gb": random.randint(50, 300),
                "percent": round(random.uniform(10, 70), 1),
                "io_read_mbps": round(random.uniform(5, 100), 2),
                "io_write_mbps": round(random.uniform(10, 150), 2)
            },
            "network": {
                "latency_ms": round(random.uniform(5, 100), 1),
                "packet_loss_percent": round(random.uniform(0, 2), 2),
                "bandwidth_up_mbps": round(random.uniform(10, 200), 2),
                "bandwidth_down_mbps": round(random.uniform(20, 500), 2)
            }
        }
    
    def get_all_demo_data(self) -> Dict[str, Any]:
        """Get complete demo data package"""
        
        return {
            "sessions": self.generate_sessions(),
            "alerts": self.generate_alerts(),
            "logs": self.generate_logs(),
            "metrics_history": self.generate_metrics_history(),
            "topic_metrics": self.generate_topic_metrics(),
            "resources": self.generate_resource_stats(),
            "segments": {sid: self.generate_segments(sid) for sid in self.session_ids}
        }
