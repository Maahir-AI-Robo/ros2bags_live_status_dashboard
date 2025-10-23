#!/bin/bash

################################################################################
# ROS2 Live Recorder Dashboard Launcher
# Handles environment setup and Qt plugin conflicts
################################################################################

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_DIR="$SCRIPT_DIR/venv"
CV2_QT_PATH="$HOME/.local/lib/python3.10/site-packages/cv2/qt"
CV2_QT_BAK="$HOME/.local/lib/python3.10/site-packages/cv2/qt.bak"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  🎭 ROS2 Live Recorder Dashboard Launcher${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Restoring OpenCV Qt plugins...${NC}"
    if [ -d "$CV2_QT_BAK" ] && [ ! -d "$CV2_QT_PATH" ]; then
        mv "$CV2_QT_BAK" "$CV2_QT_PATH"
        echo -e "${GREEN}✅ OpenCV Qt plugins restored${NC}"
    fi
}

# Set trap to cleanup on exit
trap cleanup EXIT

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}❌ Virtual environment not found at $VENV_DIR${NC}"
    echo -e "${YELLOW}Please run: python3 -m venv $VENV_DIR --system-site-packages${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Virtual environment found${NC}"

# Activate virtual environment
source "$VENV_DIR/bin/activate"
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Fix Qt plugin conflict by temporarily moving OpenCV's Qt
echo -e "${BLUE}Checking Qt plugin setup...${NC}"
if [ -d "$CV2_QT_PATH" ]; then
    echo -e "${YELLOW}⚠️  OpenCV Qt plugins found, moving to prevent conflicts...${NC}"
    mv "$CV2_QT_PATH" "$CV2_QT_BAK"
    echo -e "${GREEN}✅ Qt plugin conflict resolved${NC}"
elif [ -d "$CV2_QT_BAK" ]; then
    echo -e "${GREEN}✅ Qt plugins already isolated${NC}"
fi
echo ""

# Set Qt environment variables
export QT_QPA_PLATFORM=xcb
export QT_STYLE_OVERRIDE=fusion
export QT_FONT_DPI=96

# Determine which dashboard to launch
DASHBOARD_TYPE="${1:-demo}"

if [ "$DASHBOARD_TYPE" = "demo" ]; then
    echo -e "${BLUE}Launching: 🎭 DEMO Dashboard (with mock data)${NC}"
    echo -e "${YELLOW}Mode: Standalone demo with simulated ROS2 data${NC}"
    echo -e "${YELLOW}No server connection required${NC}"
    echo ""
    python demo_dashboard/main.py
elif [ "$DASHBOARD_TYPE" = "real" ]; then
    echo -e "${BLUE}Launching: 📊 REAL Dashboard (production mode)${NC}"
    echo -e "${YELLOW}Mode: Connecting to edge server${NC}"
    echo -e "${YELLOW}Make sure edge server is running on localhost:8000${NC}"
    echo ""
    python -m dashboard_pyqt5.main
elif [ "$DASHBOARD_TYPE" = "help" ]; then
    echo -e "${BLUE}Usage: ./launch_dashboard.sh [OPTION]${NC}"
    echo ""
    echo "Options:"
    echo "  demo    Launch demo dashboard with mock data (default)"
    echo "  real    Launch production dashboard (requires edge server)"
    echo "  help    Show this help message"
    echo ""
else
    echo -e "${RED}❌ Unknown dashboard type: $DASHBOARD_TYPE${NC}"
    echo "Use './launch_dashboard.sh help' for usage information"
    exit 1
fi
