#!/bin/bash
# Demo Dashboard Launcher

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv_dashboard"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}================================================${NC}"
echo -e "${GREEN}🎭 PyQt5 Recording Dashboard - DEMO MODE${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""

echo -e "${YELLOW}ℹ️  Demo Features:${NC}"
echo "  • Realistic mock data (no server required)"
echo "  • 3 sample recording sessions"
echo "  • Real-time metric animations"
echo "  • 12+ alert types"
echo "  • 50+ log entries"
echo "  • 8 ROS2 topic examples"
echo "  • System resource monitoring"
echo "  • All dashboard features enabled"
echo ""

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Running setup...${NC}"
    bash "$PROJECT_DIR/setup_dashboard.sh"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Create demo logs directory
mkdir -p "$PROJECT_DIR/demo_dashboard/logs"

echo -e "${GREEN}✓ Launching demo dashboard...${NC}"
echo ""

# Launch demo
cd "$PROJECT_DIR"
python demo_dashboard/main.py "$@"
