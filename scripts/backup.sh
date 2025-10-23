#!/bin/bash
# Backup script for ROS2 Recorder sessions

set -e

BACKUP_DIR="${1:-.}/backups"
SESSION_ID="${2:-all}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR"

echo "Starting backup of ROS2 Recorder sessions..."
echo "Backup directory: $BACKUP_DIR"

if [ "$SESSION_ID" = "all" ]; then
    echo "Backing up all sessions..."
    tar -czf "$BACKUP_DIR/ros2-recordings-$TIMESTAMP.tar.gz" /data/recordings 2>/dev/null || true
    echo "Backup complete: $BACKUP_DIR/ros2-recordings-$TIMESTAMP.tar.gz"
else
    echo "Backing up session: $SESSION_ID"
    tar -czf "$BACKUP_DIR/session-$SESSION_ID-$TIMESTAMP.tar.gz" \
        /data/recordings/manifests/$SESSION_ID.json \
        /data/recordings/$SESSION_ID 2>/dev/null || true
    echo "Backup complete: $BACKUP_DIR/session-$SESSION_ID-$TIMESTAMP.tar.gz"
fi

# Show backup size
du -sh "$BACKUP_DIR"/*latest* 2>/dev/null || du -sh "$BACKUP_DIR"/* 2>/dev/null | tail -1
