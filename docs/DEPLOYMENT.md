# ROS2 Recorder - Deployment Guide

## Deployment Architectures

### Development (Docker Compose)
Ideal for local testing and development.

```bash
docker-compose up -d
```

### Production (Kubernetes)
Recommended for production deployments.

```bash
# Create namespace and deploy
kubectl apply -f k8s/recorder.yaml
kubectl apply -f k8s/edge-server.yaml
kubectl apply -f k8s/dashboard.yaml

# Verify deployment
kubectl get pods -n ros2-recorder
kubectl get services -n ros2-recorder
```

## Configuration

### Environment Variables

```bash
# Core
ROS_DOMAIN_ID=0
RECORDER_CONFIG=/app/config/recorder_config.yaml
EDGE_SERVER_CONFIG=/app/config/edge_server_config.yaml

# Security
RECORDER_ENCRYPTION_KEY=<32-byte-hex-key>
CLOUD_AUTH_TOKEN=<auth-token>

# Storage
STORAGE_PATH=/data/recordings
STORAGE_QUOTA_GB=500

# Monitoring
LOG_LEVEL=INFO
METRICS_PORT=9090
```

### Configuration Files

Create YAML configuration files for each component:

**recorder_config.yaml:**
```yaml
recorder:
  discovery:
    mode: auto
    max_topics: 50
  buffering:
    global_max_size_mb: 2048
    flush_interval_seconds: 30
  storage:
    local_path: /data/recordings
    compression: zstd
```

**edge_server_config.yaml:**
```yaml
edge_server:
  storage:
    data_path: /data/storage
  queue:
    concurrent_uploads: 3
    chunk_size_mb: 10
  cloud:
    enabled: true
    endpoint: https://cloud.example.com
```

## Security

### Encryption at Rest
```bash
# Generate encryption key
openssl rand -hex 32 > encryption.key

# Set environment variable
export RECORDER_ENCRYPTION_KEY=$(cat encryption.key | tr -d '\n')

# Store in Kubernetes secret
kubectl create secret generic recorder-secrets \
  --from-file=encryption-key=encryption.key \
  -n ros2-recorder
```

### TLS/HTTPS
```yaml
# Update edge server config
edge_server:
  tls:
    enabled: true
    cert_path: /etc/certs/server.crt
    key_path: /etc/certs/server.key
```

### Access Control (Kubernetes RBAC)
```bash
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: recorder-operator
  namespace: ros2-recorder
rules:
- apiGroups: [""]
  resources: ["pods", "pods/log"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["apps"]
  resources: ["deployments"]
  verbs: ["get", "list", "watch"]
EOF
```

## Storage

### Local Storage
```bash
# Check usage
df -h /data

# Configure retention
# Edit edge_server_config.yaml:
edge_server:
  storage:
    retention_policy:
      local_max_age_days: 30
      auto_cleanup: true
```

### Cloud Storage Integration

**AWS S3:**
```bash
# Set credentials
export AWS_ACCESS_KEY_ID=<key>
export AWS_SECRET_ACCESS_KEY=<secret>

# Configure in edge_server_config.yaml
cloud:
  storage_type: s3
  s3_bucket: ros2-recordings
  s3_region: us-west-2
```

**Google Cloud Storage:**
```bash
# Set credentials
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# Configure
cloud:
  storage_type: gcs
  gcs_bucket: ros2-recordings
```

## Monitoring & Observability

### Prometheus Metrics
```bash
# Access Prometheus
http://localhost:9090

# Example queries:
# - Message rate: rate(recorder_messages_total[1m])
# - Buffer occupancy: recorder_buffer_occupancy_percent
# - Upload queue: edge_server_upload_queue_size
```

### Grafana Dashboards
```bash
# Access Grafana
http://localhost:3001
# Default credentials: admin / admin

# Import dashboard
# Settings → Data Sources → Add Prometheus
# Dashboards → Import → Select dashboard JSON
```

### Logging
```bash
# View logs
docker logs ros2-recorder -f
docker logs ros2-edge-server -f
docker logs ros2-dashboard -f

# Configure log level
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## Scaling & Performance

### Single Machine (Small Scale)
```yaml
# recorder_config.yaml
buffering:
  global_max_size_mb: 1024  # 1GB
  flush_interval_seconds: 60

edge_server:
  queue:
    concurrent_uploads: 1
    chunk_size_mb: 5
```

### Multi-Machine (Large Scale)
```yaml
# recorder_config.yaml
buffering:
  global_max_size_mb: 4096  # 4GB
  flush_interval_seconds: 15

edge_server:
  queue:
    concurrent_uploads: 5
    chunk_size_mb: 20
```

### High-Bandwidth Topics
```yaml
# recorder_config.yaml
buffering:
  per_topic_max_size_mb: 500
  alignment_window_ms: 50

storage:
  compression: "none"  # Skip compression for speed
  segment_max_size_mb: 200
```

## Backup & Disaster Recovery

### Automated Backups
```bash
# Daily backup script (crontab)
0 2 * * * /path/to/scripts/backup.sh /backups

# Check backup status
ls -lh /backups/
```

### Manual Backup
```bash
# Backup all sessions
tar -czf backups/ros2-recordings-$(date +%Y%m%d).tar.gz /data/recordings

# Backup specific session
tar -czf backups/session-abc123.tar.gz /data/recordings/manifests/session-abc123.json /data/recordings/session-abc123
```

### Recovery
```bash
# Restore from backup
tar -xzf backups/ros2-recordings-20250101.tar.gz -C /

# Verify data integrity
/path/to/scripts/verify_integrity.sh
```

## Troubleshooting

### Container Won't Start
```bash
# Check logs
docker logs ros2-recorder

# Common issues:
# - ROS2 not available: Install ROS2 on host
# - Port already in use: Change port mapping
# - Volume not writable: Check permissions on /data
```

### High Memory Usage
```bash
# Reduce buffer sizes
buffering:
  per_topic_max_size_mb: 50  # From 100
  global_max_size_mb: 1024    # From 2048

# Increase flush frequency
flush_interval_seconds: 15  # From 30
```

### Disk Running Out
```bash
# Clean old sessions
curl -X POST http://localhost:8080/api/v1/cleanup \
  -H "Content-Type: application/json" \
  -d '{"older_than_days": 30}'

# Increase storage quota
# Edit Kubernetes PVC or Docker volume size
```

### Upload Failures
```bash
# Check queue
curl http://localhost:8080/api/v1/sync/queue

# Trigger manual retry
curl -X POST http://localhost:8080/api/v1/sync/trigger \
  -d '{"force": true}'

# Check cloud connectivity
curl -I https://cloud.example.com/api/v1/health
```

## Maintenance

### Daily
```bash
# Health check
/path/to/scripts/health_check.sh

# Review logs for errors
docker logs ros2-recorder 2>&1 | grep ERROR
```

### Weekly
```bash
# Backup data
/path/to/scripts/backup.sh

# Verify integrity
/path/to/scripts/verify_integrity.sh

# Check storage utilization
du -sh /data/recordings
```

### Monthly
```bash
# Clean old sessions
curl -X POST http://localhost:8080/api/v1/cleanup \
  -H "Content-Type: application/json" \
  -d '{"older_than_days": 90}'

# Rotate logs
logrotate /etc/logrotate.d/ros2-recorder
```

## Upgrade Procedure

```bash
# 1. Backup current state
/path/to/scripts/backup.sh

# 2. Pull latest images
docker-compose pull

# 3. Stop current deployment
docker-compose down

# 4. Update configuration if needed
# Review CHANGELOG.md for breaking changes

# 5. Start new deployment
docker-compose up -d

# 6. Verify health
/path/to/scripts/health_check.sh
```

## Additional Resources

- [Configuration Reference](CONFIG.md)
- [API Reference](API.md)
- [Troubleshooting Guide](TROUBLESHOOTING.md)
- [Architecture Overview](ARCHITECTURE.md)
