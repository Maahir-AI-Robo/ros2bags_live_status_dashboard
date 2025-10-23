#!/bin/bash
# PyQt5 Dashboard - Installation & Launch Script

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv_dashboard"
REQUIREMENTS_DASHBOARD="$PROJECT_DIR/requirements.txt"

echo "🚀 PyQt5 ROS2 Recording Dashboard Setup"
echo "========================================"

# Check Python version
echo "✓ Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.9"

if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"; then
    echo "❌ Python 3.9+ required (found: $PYTHON_VERSION)"
    exit 1
fi
echo "  Python $PYTHON_VERSION ✓"

# Setup virtual environment if needed
if [ ! -d "$VENV_DIR" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    echo "  Virtual environment created at $VENV_DIR"
fi

# Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source "$VENV_DIR/bin/activate"

# Upgrade pip
echo ""
echo "📥 Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Install requirements
echo ""
echo "📚 Installing dependencies..."
pip install -q -r "$REQUIREMENTS_DASHBOARD"

echo ""
echo "✅ Setup complete!"
echo ""
echo "📖 Next steps:"
echo "   1. Source environment: source $VENV_DIR/bin/activate"
echo "   2. Start dashboard:   python $PROJECT_DIR/dashboard_pyqt5/main.py"
echo "   3. Or use: ./run_dashboard.sh"
echo ""
echo "💡 Tips:"
echo "   - Make sure edge server is running: docker-compose up -d"
echo "   - Configure server URL in ~/.ros2dashboard/config.yaml"
echo "   - Check logs at dashboard_pyqt5/logs/dashboard.log"
