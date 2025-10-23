#!/bin/bash
# Health check script for ROS2 Recorder

set -e

echo "=== ROS2 Recorder Health Check ==="
echo "Date: $(date)"

# Check services
echo -e "\n1. Service Status:"
if command -v kubectl &> /dev/null; then
    kubectl get pods -n ros2-recorder 2>/dev/null || echo "Kubernetes not available"
else
    echo "Docker containers:"
    docker ps --filter "label=com.example.ros2-recorder" 2>/dev/null || docker ps -a 2>/dev/null | grep -E "ros2|recorder|edge" || echo "Docker containers info unavailable"
fi

# Check storage
echo -e "\n2. Storage Usage:"
if [ -d "/data" ]; then
    df -h /data | tail -1
else
    echo "Data directory not found"
fi

# Check API health
echo -e "\n3. Edge Server Health:"
curl -s -m 5 http://localhost:8080/health | python3 -m json.tool 2>/dev/null || echo "Edge server not responding"

# Check metrics
echo -e "\n4. Key Metrics (sampling):"
if curl -s -m 5 http://localhost:9091/metrics &>/dev/null; then
    curl -s http://localhost:9091/metrics 2>/dev/null | grep -E "up|requests|errors|latency" | head -5 || echo "Metrics available but parsing failed"
else
    echo "Metrics endpoint not responding"
fi

# Check logs for errors
echo -e "\n5. Recent Errors (if any):"
if [ -d "/data/recordings/logs" ]; then
    grep -i "error\|failed" /data/recordings/logs/recorder.log 2>/dev/null | tail -3 || echo "No recent errors"
else
    echo "Log directory not found"
fi

echo -e "\n=== Health Check Complete ==="
