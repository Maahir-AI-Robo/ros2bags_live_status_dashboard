#!/bin/bash
# PyQt5 Dashboard - Launch Script

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv_dashboard"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Launching ROS2 Recording Dashboard${NC}"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Running setup...${NC}"
    bash "$PROJECT_DIR/setup_dashboard.sh"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Create logs directory
mkdir -p "$PROJECT_DIR/dashboard_pyqt5/logs"

# Check if server is running
echo ""
echo "🔍 Checking edge server connection..."
if ! curl -s http://localhost:8080/health > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Edge server not responding at http://localhost:8080${NC}"
    echo -e "${YELLOW}    Make sure it's running: docker-compose up -d${NC}"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}✓ Starting dashboard...${NC}"
echo ""

# Launch dashboard
cd "$PROJECT_DIR"
python dashboard_pyqt5/main.py "$@"
