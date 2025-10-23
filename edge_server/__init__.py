"""Edge Server - HTTP and WebSocket server for ROS2 recorder"""

from fastapi import FastAPI, WebSocket, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import asyncio
import json

# Request models
class SegmentUploadRequest(BaseModel):
    session_id: str
    segment_id: str
    sequence_number: int
    topics: List[str]
    start_timestamp_ns: int
    end_timestamp_ns: int
    message_count: int
    byte_size: int
    checksum_sha256: str
    file_path: str

class ManifestUpdateRequest(BaseModel):
    session_id: str
    status: str
    topics: List[str]
    start_timestamp_ns: int
    end_timestamp_ns: Optional[int]
    segment_count: int
    total_messages: int
    total_bytes: int
    segments: List[dict]

class RecorderControlRequest(BaseModel):
    action: str  # START, STOP, PAUSE, RESUME
    session_id: str

class SyncTriggerRequest(BaseModel):
    session_id: Optional[str] = None
    force: bool = False

# Initialize FastAPI app
app = FastAPI(title="ROS2 Edge Server")

# Global state
websocket_clients: List[WebSocket] = []
segments_stored = {}
sessions_index = {}

@app.post("/api/v1/segments")
async def upload_segment(request: SegmentUploadRequest):
    """Accept segment upload from recorder."""
    try:
        # Store segment metadata
        segments_stored[request.segment_id] = {
            "session_id": request.session_id,
            "sequence": request.sequence_number,
            "size": request.byte_size,
            "checksum": request.checksum_sha256,
            "status": "queued"
        }
        
        # Broadcast event to dashboard
        await broadcast_event({
            "type": "segment_uploaded",
            "session_id": request.session_id,
            "segment_id": request.segment_id,
            "byte_size": request.byte_size
        })
        
        return {
            "segment_id": request.segment_id,
            "status": "queued",
            "storage_path": f"/data/storage/{request.session_id}/{request.segment_id}.bin"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/manifests")
async def update_manifest(request: ManifestUpdateRequest):
    """Update session manifest."""
    try:
        sessions_index[request.session_id] = {
            "status": request.status,
            "topics": request.topics,
            "total_bytes": request.total_bytes,
            "segment_count": request.segment_count
        }
        
        await broadcast_event({
            "type": "session_status",
            "session_id": request.session_id,
            "status": request.status,
            "total_bytes": request.total_bytes
        })
        
        return {"session_id": request.session_id, "status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/sessions")
async def list_sessions(status: Optional[str] = None, limit: int = 50, offset: int = 0):
    """List all sessions."""
    sessions = []
    for session_id, session_data in sessions_index.items():
        if status is None or session_data.get("status") == status:
            sessions.append({
                "session_id": session_id,
                **session_data
            })
    
    return {
        "sessions": sessions[offset:offset+limit],
        "total": len(sessions),
        "limit": limit,
        "offset": offset
    }

@app.get("/api/v1/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session details."""
    if session_id not in sessions_index:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"session_id": session_id, **sessions_index[session_id]}

@app.post("/api/v1/recorder/control")
async def recorder_control(request: RecorderControlRequest):
    """Control recorder (START, STOP, PAUSE, RESUME)."""
    try:
        action = request.action.upper()
        
        if action not in ["START", "STOP", "PAUSE", "RESUME"]:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        # Simulate recorder control
        if action == "START":
            sessions_index[request.session_id] = {
                "status": "recording",
                "topics": ["sensor_data", "imu", "camera"],
                "total_bytes": 0,
                "segment_count": 0,
                "start_time": "2025-10-23T22:12:00Z"
            }
            await broadcast_event({
                "type": "recorder_started",
                "session_id": request.session_id,
                "timestamp": "now"
            })
        elif action == "STOP":
            if request.session_id in sessions_index:
                sessions_index[request.session_id]["status"] = "stopped"
            await broadcast_event({
                "type": "recorder_stopped",
                "session_id": request.session_id,
                "timestamp": "now"
            })
        elif action == "PAUSE":
            if request.session_id in sessions_index:
                sessions_index[request.session_id]["status"] = "paused"
            await broadcast_event({
                "type": "recorder_paused",
                "session_id": request.session_id,
                "timestamp": "now"
            })
        elif action == "RESUME":
            if request.session_id in sessions_index:
                sessions_index[request.session_id]["status"] = "recording"
            await broadcast_event({
                "type": "recorder_resumed",
                "session_id": request.session_id,
                "timestamp": "now"
            })
        
        return {
            "success": True,
            "action": action,
            "session_id": request.session_id,
            "message": f"Recorder {action.lower()} executed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time events."""
    await websocket.accept()
    websocket_clients.append(websocket)
    
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(30)
            await websocket.send_json({"type": "ping"})
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        websocket_clients.remove(websocket)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.post("/api/v1/sync/trigger")
async def trigger_sync(request: SyncTriggerRequest):
    """Trigger cloud sync."""
    try:
        sync_job = {
            "sync_id": f"sync_{len(segments_stored)}",
            "session_id": request.session_id or "all",
            "force": request.force,
            "status": "queued",
            "timestamp": "2025-10-23T22:12:00Z"
        }
        
        await broadcast_event({
            "type": "sync_triggered",
            "sync_id": sync_job["sync_id"],
            "session_id": sync_job["session_id"],
            "force": request.force
        })
        
        return {
            "success": True,
            "sync_id": sync_job["sync_id"],
            "message": "Sync job queued",
            "details": sync_job
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/sync/queue")
async def get_sync_queue():
    """Get sync queue."""
    try:
        # Return mock sync queue
        queue = [
            {
                "sync_id": "sync_1",
                "session_id": "session_001",
                "status": "in_progress",
                "progress": 45,
                "estimated_time": "2m 30s"
            },
            {
                "sync_id": "sync_2",
                "session_id": "session_002",
                "status": "queued",
                "progress": 0,
                "estimated_time": "5m"
            }
        ]
        return {"queue": queue, "count": len(queue)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ready")
async def readiness():
    """Readiness check endpoint."""
    return {"status": "ready"}

async def broadcast_event(event: dict):
    """Broadcast event to all connected WebSocket clients."""
    dead_clients = []
    for client in websocket_clients:
        try:
            await client.send_json(event)
        except Exception:
            dead_clients.append(client)
    
    # Remove dead clients
    for client in dead_clients:
        if client in websocket_clients:
            websocket_clients.remove(client)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
