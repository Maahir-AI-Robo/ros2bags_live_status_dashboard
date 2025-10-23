#!/bin/bash

################################################################################
# ROS2 Live Recorder - Main Recorder Launcher
# Starts the actual ROS2 topic recorder
################################################################################

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_DIR="$SCRIPT_DIR/venv"
CONFIG_FILE="${1:-config/recorder_config.yaml}"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  📡 ROS2 Live Recorder${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}❌ Virtual environment not found at $VENV_DIR${NC}"
    exit 1
fi

# Activate virtual environment (with ROS2)
source "$VENV_DIR/bin/activate"
echo -e "${GREEN}✅ Virtual environment activated${NC}"

# Check ROS2 environment
if ! command -v ros2 &> /dev/null; then
    echo -e "${YELLOW}⚠️  ROS2 not found in PATH, checking system installation...${NC}"
    if [ -f /opt/ros/humble/setup.bash ]; then
        source /opt/ros/humble/setup.bash
        echo -e "${GREEN}✅ ROS2 Humble environment loaded${NC}"
    else
        echo -e "${RED}❌ ROS2 not found. Please install ROS2 Humble${NC}"
        exit 1
    fi
fi
echo ""

# Check config file
if [ ! -f "$CONFIG_FILE" ]; then
    echo -e "${YELLOW}⚠️  Config file not found: $CONFIG_FILE${NC}"
    echo -e "${YELLOW}Using default configuration...${NC}"
    CONFIG_FILE=""
fi

echo -e "${BLUE}Starting Recorder...${NC}"
if [ -n "$CONFIG_FILE" ]; then
    echo -e "${YELLOW}Config: $CONFIG_FILE${NC}"
fi
echo ""

cd "$SCRIPT_DIR"
python -m recorder.main ${CONFIG_FILE:+--config "$CONFIG_FILE"}
