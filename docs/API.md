# API Reference - ROS2 Recorder

## Base URLs
- HTTP: `http://localhost:8080`
- WebSocket: `ws://localhost:8765`

## REST API Endpoints

### Segments

#### POST /api/v1/segments
Upload a recorded segment.

**Request:**
```json
{
  "session_id": "session-123",
  "segment_id": "seg-001",
  "sequence_number": 1,
  "topics": ["/camera/image_raw", "/lidar/points"],
  "start_timestamp_ns": 1729584000000000000,
  "end_timestamp_ns": 1729584060000000000,
  "message_count": 12500,
  "byte_size": 52428800,
  "checksum_sha256": "abc123def456...",
  "file_path": "/data/recordings/session-123/segment-001.bin"
}
```

**Response (202 Accepted):**
```json
{
  "segment_id": "seg-001",
  "status": "queued",
  "storage_path": "/data/storage/session-123/seg-001.bin"
}
```

**Status Codes:**
- `202` - Segment accepted and queued for upload
- `400` - Invalid request format
- `500` - Server error

---

### Manifests

#### POST /api/v1/manifests
Update session manifest.

**Request:**
```json
{
  "session_id": "session-123",
  "status": "RECORDING",
  "topics": ["/camera/image_raw"],
  "start_timestamp_ns": 1729584000000000000,
  "end_timestamp_ns": 1729584060000000000,
  "segment_count": 10,
  "total_messages": 125000,
  "total_bytes": 524288000,
  "segments": [
    {
      "segment_id": "seg-001",
      "sequence": 1,
      "checksum": "abc123def456..."
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "session_id": "session-123",
  "updated_at": "2025-10-22T10:30:00Z"
}
```

---

### Sessions

#### GET /api/v1/sessions
List all sessions.

**Query Parameters:**
- `status` - Filter by status (optional)
- `limit` - Max results (default: 50)
- `offset` - Pagination offset (default: 0)

**Response:**
```json
{
  "sessions": [
    {
      "session_id": "session-123",
      "status": "RECORDING",
      "start_time": "2025-10-22T10:00:00Z",
      "total_bytes": 524288000,
      "uploaded_bytes": 262144000,
      "total_messages": 125000,
      "segment_count": 10
    }
  ],
  "total": 100,
  "limit": 50,
  "offset": 0
}
```

#### GET /api/v1/sessions/{session_id}
Get detailed session information.

**Response:**
```json
{
  "session_id": "session-123",
  "status": "RECORDING",
  "topics": ["/camera/image_raw", "/lidar/points"],
  "start_time": "2025-10-22T10:00:00Z",
  "end_time": null,
  "total_bytes": 524288000,
  "uploaded_bytes": 262144000,
  "total_messages": 125000,
  "segment_count": 10,
  "segments": [
    {
      "segment_id": "seg-001",
      "sequence": 1,
      "size": 52428800,
      "upload_status": "complete"
    }
  ]
}
```

---

### Recorder Control

#### POST /api/v1/recorder/control
Control recorder operations.

**Request:**
```json
{
  "action": "START",
  "session_id": "session-456",
  "config": {
    "topics": ["topic1", "topic2"],
    "qos_overrides": {
      "/camera/image_raw": {
        "reliability": "BEST_EFFORT"
      }
    }
  }
}
```

**Actions:**
- `START` - Start recording
- `STOP` - Stop recording
- `PAUSE` - Pause recording
- `RESUME` - Resume recording

**Response (200 OK):**
```json
{
  "session_id": "session-456",
  "status": "RECORDING",
  "message": "Recording started successfully"
}
```

---

### Sync Management

#### POST /api/v1/sync/trigger
Manually trigger re-sync.

**Request:**
```json
{
  "session_id": "session-123",
  "force": false
}
```

**Response (202 Accepted):**
```json
{
  "job_ids": ["job-001", "job-002"],
  "message": "Sync triggered for 2 segments"
}
```

#### GET /api/v1/sync/queue
Get upload queue status.

**Response:**
```json
{
  "queue": [
    {
      "job_id": "job-001",
      "segment_id": "seg-001",
      "session_id": "session-123",
      "status": "queued",
      "retry_count": 0,
      "created_at": "2025-10-22T10:00:00Z"
    }
  ],
  "total_pending": 5,
  "total_bytes_pending": 262144000
}
```

---

### Health & Status

#### GET /health
Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "healthy"
}
```

#### GET /ready
Readiness check endpoint.

**Response (200 OK):**
```json
{
  "status": "ready"
}
```

---

## WebSocket API

### Connection
```javascript
const ws = new WebSocket('ws://localhost:8765/ws/events');
```

### Message Types

#### 1. Topic Metrics
Sent ~1 per second when recording.

```json
{
  "type": "topic_metrics",
  "timestamp": "2025-10-22T10:30:00Z",
  "session_id": "session-123",
  "metrics": [
    {
      "topic": "/camera/image_raw",
      "message_rate_hz": 30.2,
      "byte_rate_mbps": 12.5,
      "buffer_occupancy_percent": 45.3,
      "dropped_messages": 0
    }
  ]
}
```

#### 2. Upload Progress
Sent during active uploads.

```json
{
  "type": "upload_progress",
  "timestamp": "2025-10-22T10:30:00Z",
  "session_id": "session-123",
  "segment_id": "seg-001",
  "uploaded_bytes": 26214400,
  "total_bytes": 52428800,
  "percent_complete": 50.0,
  "upload_rate_mbps": 10.2
}
```

#### 3. Alerts
Sent when thresholds are exceeded.

```json
{
  "type": "alert",
  "timestamp": "2025-10-22T10:30:00Z",
  "severity": "WARNING",
  "category": "BUFFER_OCCUPANCY",
  "message": "Topic /lidar/points buffer at 85%",
  "session_id": "session-123",
  "topic": "/lidar/points"
}
```

#### 4. Logs
Sent periodically with important events.

```json
{
  "type": "log",
  "timestamp": "2025-10-22T10:30:00Z",
  "level": "INFO",
  "component": "recorder",
  "session_id": "session-123",
  "message": "Flushed segment 42 with 2500 messages"
}
```

#### 5. Session Status
Sent when session state changes.

```json
{
  "type": "session_status",
  "timestamp": "2025-10-22T10:30:00Z",
  "session_id": "session-123",
  "status": "RECORDING",
  "total_bytes": 524288000,
  "uploaded_bytes": 262144000,
  "pending_bytes": 262144000
}
```

---

## Error Handling

### Error Response Format
```json
{
  "error": {
    "code": "REC-001",
    "message": "Topic not found",
    "details": "Topic '/nonexistent/topic' does not exist"
  }
}
```

### Common Error Codes
| Code | Message | Solution |
|------|---------|----------|
| 400 | Invalid request | Check request format and parameters |
| 404 | Not found | Verify session_id or segment_id exists |
| 409 | Conflict | Resource already exists or operation invalid |
| 500 | Server error | Check server logs for details |
| 503 | Service unavailable | Server is starting up or overloaded |

---

## Rate Limiting

- **Requests per second**: 100
- **Concurrent connections**: 100 per client
- **Upload queue size**: 10,000 segments

---

## Authentication

Currently supports token-based authentication (optional):

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8080/api/v1/sessions
```

---

## SDK Examples

### Python
```python
import requests

# Start recording
response = requests.post(
    'http://localhost:8080/api/v1/recorder/control',
    json={'action': 'START', 'session_id': 'my-session'}
)
print(response.json())

# List sessions
response = requests.get('http://localhost:8080/api/v1/sessions')
for session in response.json()['sessions']:
    print(f"{session['session_id']}: {session['status']}")
```

### JavaScript
```javascript
// Fetch sessions
fetch('http://localhost:8080/api/v1/sessions')
  .then(r => r.json())
  .then(data => console.log(data.sessions));

// WebSocket events
const ws = new WebSocket('ws://localhost:8765/ws/events');
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log(`${msg.type}: ${msg.message}`);
};
```

### cURL
```bash
# Get session status
curl http://localhost:8080/api/v1/sessions/session-123

# Trigger sync
curl -X POST http://localhost:8080/api/v1/sync/trigger \
  -H "Content-Type: application/json" \
  -d '{"session_id":"session-123","force":true}'
```

---

## Versioning

Current API version: **v1**

All endpoints are prefixed with `/api/v1/`. Future versions will use `/api/v2/`, etc.

---

## Changelog

### v1.0 (2025-10-22)
- Initial API release
- Session management endpoints
- Segment upload endpoints
- WebSocket event streaming
- Sync queue management
