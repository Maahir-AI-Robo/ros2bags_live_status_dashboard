#!/bin/bash
# Setup script for ROS2 Recorder

set -e

echo "======================================"
echo "ROS2 Recorder - Setup Script"
echo "======================================"
echo

# Check Python version
python3 --version

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create data directories
echo "Creating data directories..."
mkdir -p data/recordings/logs
mkdir -p data/storage
mkdir -p data/index
mkdir -p data/queue

# Create environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << 'EOF'
# ROS2 Environment
ROS_DOMAIN_ID=0

# Recorder
RECORDER_CONFIG=./config/recorder_config.yaml
RECORDER_ENCRYPTION_KEY=

# Edge Server  
EDGE_SERVER_CONFIG=./config/edge_server_config.yaml
CLOUD_AUTH_TOKEN=

# Storage
STORAGE_PATH=./data
STORAGE_QUOTA_GB=500

# Logging
LOG_LEVEL=INFO

# Dashboard
REACT_APP_BACKEND_URL=http://localhost:8080
REACT_APP_WS_URL=ws://localhost:8765
EOF
    echo ".env created - please update with your settings"
fi

echo
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo
echo "Next steps:"
echo "1. Review and update .env file"
echo "2. Update config files in config/"
echo "3. Run: docker-compose up -d"
echo "4. Access dashboard: http://localhost:3000"
echo
