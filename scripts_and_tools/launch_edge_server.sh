#!/bin/bash

################################################################################
# ROS2 Live Recorder - Edge Server Launcher
# Starts the FastAPI server for the production dashboard
################################################################################

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_DIR="$SCRIPT_DIR/venv"
PORT="${1:-8000}"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  🚀 ROS2 Live Recorder - Edge Server${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}❌ Virtual environment not found at $VENV_DIR${NC}"
    exit 1
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Start the server
echo -e "${BLUE}Starting Edge Server on port $PORT...${NC}"
echo -e "${YELLOW}API will be available at: http://localhost:$PORT${NC}"
echo -e "${YELLOW}WebSocket available at: ws://localhost:$PORT/ws${NC}"
echo -e "${YELLOW}API docs available at: http://localhost:$PORT/docs${NC}"
echo ""

cd "$SCRIPT_DIR"

# Check if edge_server is a module or package
if [ -d "edge_server" ]; then
    python -m uvicorn edge_server:app --host 0.0.0.0 --port "$PORT" --reload
else
    echo -e "${RED}❌ edge_server module not found${NC}"
    exit 1
fi
