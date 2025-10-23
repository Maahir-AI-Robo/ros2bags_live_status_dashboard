# 🎯 ROS2 Recording Dashboard - How to Run Guide

Complete instructions for running both the demo and production dashboards with all features and workflows.

---

## SECTION 1: PREREQUISITES & SETUP

### 1.1 System Requirements

- ✅ Python 3.10+
- ✅ PyQt5 (GUI framework)
- ✅ FastAPI & Uvicorn (for edge server)
- ✅ Linux/macOS/Windows with display server
- ✅ 2GB RAM minimum
- ✅ 1GB free disk space

### 1.2 Installation Steps

**Step 1: Clone or navigate to repository**
```bash
cd /path/to/ros2bags_live_recorder_status
```

**Step 2: Create virtual environment (recommended)**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Step 3: Install dependencies**
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For testing
```

**Step 4: Verify installation**
```bash
python3 -c "import PyQt5; print('✅ PyQt5 installed')"
python3 -c "import fastapi; print('✅ FastAPI installed')"
python3 -c "import pytest; print('✅ pytest installed')"
```

---

## SECTION 2: RUNNING THE DEMO DASHBOARD

### 2.1 Quick Start (Recommended for First-Time Users)

**Option 1: Using shell script (recommended)**
```bash
./scripts_and_tools/run_demo_dashboard.sh
```

**Option 2: Direct Python**
```bash
python3 demo_dashboard/main.py
```

**Expected Output:**
```
✅ Demo dashboard launched successfully
[GUI window opens with demo data]
```

**What You'll See:**
- 📊 Dashboard tab with live metrics visualization
- 📁 Sessions tab with 3 sample recording sessions
- 📈 Metrics tab with historical performance graphs
- ⚠️ Alerts tab with system notifications
- 📝 Logs tab with event history
- 📡 Topics tab with ROS2 topic information

### 2.2 Demo Dashboard Features

**🎮 Recording Controls:**
- ▶️ Start Recording - Begin capturing ROS2 topics
- ⏸️ Pause Recording - Temporarily stop recording
- ⏹️ Stop Recording - End recording session and save data

**📁 Session Management:**
- ➕ New Session - Create a new recording session
- 📂 Open Session - Load an existing session

**📊 Data Operations:**
- ☁️ Sync to Cloud - Upload data to cloud storage
- 💾 Export Data - Export in multiple formats (HDF5, Parquet, ROS Bag 2, CSV)

**⚙️ Utilities:**
- 🔄 Refresh - Reload all data
- ⚙️ Settings - Configure dashboard preferences

### 2.3 Using the Demo Dashboard - Complete Workflow

**Workflow: Creating and Recording a Session**

**1. Create a new session**
```
Click "➕ New Session"
→ Enter session name: "my_recording_session"
→ Click "Create Session"
```

**2. Start recording**
```
Click "▶️ Start Recording"
→ System shows: "Recording started - capturing ROS2 topics"
→ Status shows: "Recording" in green
→ Data rate and metrics start updating
```

**3. Monitor data**
```
→ Watch metrics update in real-time
→ View live topic data in "Topics" tab
→ Check system alerts for any issues
```

**4. Stop recording**
```
Click "⏹️ Stop Recording"
→ System saves data: "Data saved and ready for upload"
→ Status shows: "Idle"
```

**5. Export data**
```
Click "💾 Export Data"
→ Select formats: HDF5, Parquet, ROS Bag 2
→ System exports to /exports/data/
→ Status: "Ready for machine learning pipelines"
```

**6. Sync to cloud**
```
Click "☁️ Sync to Cloud"
→ System uploads with encryption
→ Status: "Sync complete"
```

---

## SECTION 3: RUNNING THE PRODUCTION DASHBOARD

### 3.1 Quick Start (Production Setup)

**Option 1: With shell script (recommended)**
```bash
./scripts_and_tools/launch_dashboard.sh
```

**Option 2: Direct Python**
```bash
python3 -c "
import sys
from PyQt5.QtWidgets import QApplication
from dashboard_pyqt5.ui.main_window import MainWindow

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())
"
```

**Expected Output:**
```
✅ Production dashboard initialized
✅ Connected to edge server
[GUI window opens with production features]
```

### 3.2 Production Dashboard Features

All demo features PLUS:

**🎨 Advanced UI:**
- 🌙 Theme Toggle - Switch between dark/light themes
- 📌 Dockable Panels - Rearrange UI components
- 🔧 Flexible Layout - Customize your workspace

**🎯 Session Tabs:**
- Multiple recording sessions in separate tabs
- Close tabs to manage multiple sessions
- Switch between sessions instantly

**📊 Live Monitoring:**
- Real-time metrics updates
- Live alerts and notifications
- Event log streaming
- Network connectivity status

**🔌 Edge Server Integration:**
- Direct API connection to edge server
- Real-time data synchronization
- Multi-client support

### 3.3 Running with Edge Server (Recommended)

**TERMINAL 1: Start Edge Server**
```bash
./scripts_and_tools/launch_edge_server.sh
```

Or directly:
```bash
python3 edge_server/sync.py
```

**Expected Output:**
```
✅ Edge Server initialized
✅ FastAPI app running on http://localhost:8080
✅ Metrics endpoint: /metrics
✅ Ready for client connections
```

**TERMINAL 2: Start Recorder (optional)**
```bash
./scripts_and_tools/launch_recorder.sh
```

**TERMINAL 3: Start Dashboard**
```bash
./scripts_and_tools/launch_dashboard.sh
```

**Expected Output:**
```
✅ Dashboard initialized
✅ Connected to edge server: http://localhost:8080
[Dashboard GUI opens and connects to server]
```

---

## SECTION 4: RUNNING TESTS & VALIDATION

### 4.1 Test Suite Overview

Available test suites:
- **UI_FUNCTIONALITY_TEST.py** - Button and UI connectivity tests (63 tests)
- **END_TO_END_WORKFLOW_TEST.py** - Complete workflow validation (39 tests)
- **DASHBOARD_COMPREHENSIVE_TEST.py** - Dashboard feature tests (51 tests)
- **FEATURE_PARITY_TEST.py** - Feature comparison tests
- **SYSTEM_VALIDATION.py** - Full system validation

### 4.2 Running Individual Tests

**UI Functionality Test (63 tests):**
```bash
python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
```

Tests:
- ✅ API methods functionality
- ✅ Button callbacks (demo & main)
- ✅ Tab creation methods
- ✅ Data consistency
- ✅ Button signal connections

**End-to-End Workflow Test (39 tests):**
```bash
python3 tests_and_validation/END_TO_END_WORKFLOW_TEST.py
```

Tests:
- ✅ Dashboard startup
- ✅ Data loading
- ✅ Recording control workflow
- ✅ Session management
- ✅ Data export/sync

**Comprehensive Dashboard Test (51 tests):**
```bash
python3 tests_and_validation/DASHBOARD_COMPREHENSIVE_TEST.py
```

**System Validation:**
```bash
python3 tests_and_validation/SYSTEM_VALIDATION.py
```

### 4.3 Running All Tests

```bash
python3 -m pytest tests_and_validation/ -v
```

**Expected Summary:**
```
63 UI tests        → ✅ PASS (100%)
39 E2E tests       → ✅ PASS (100%)
51 Dashboard tests → ✅ PASS (100%)
6 Feature tests    → ✅ PASS (100%)

Total: 159+ tests passing
```

---

## SECTION 5: RUNNING WITH DOCKER (OPTIONAL)

### 5.1 Build Docker Images

```bash
# Recorder image
docker build -f Dockerfile.recorder -t ros2-recorder:latest .

# Edge server image
docker build -f Dockerfile.edge_server -t ros2-edge-server:latest .

# Dashboard image
docker build -f dashboard/Dockerfile -t ros2-dashboard:latest .
```

### 5.2 Run with Docker Compose

```bash
docker-compose up -d
```

**Services:**
- ✅ Recorder service
- ✅ Edge server service
- ✅ Dashboard service
- ✅ Nginx reverse proxy

**Access Dashboard:**
- Web: http://localhost:80
- API: http://localhost:8080

---

## SECTION 6: TROUBLESHOOTING

### 6.1 Common Issues

**ISSUE: "No display server" error**

Solution:
```bash
export DISPLAY=:0
python3 demo_dashboard/main.py
```

Or use Xvfb for headless systems:
```bash
xvfb-run python3 demo_dashboard/main.py
```

**ISSUE: "PyQt5 not found"**

Solution:
```bash
pip install PyQt5
pip install PyQt5-sip
```

**ISSUE: "Port 8080 already in use"**

Solution:
```bash
lsof -i :8080  # Find process using port
kill -9 <PID>  # Kill process
python3 edge_server/sync.py
```

**ISSUE: Dashboard won't connect to edge server**

Solution:
1. Verify edge server is running: `curl http://localhost:8080/health`
2. Check firewall: `sudo ufw allow 8080`
3. Check config: `config/edge_server_config.yaml`

**ISSUE: Tests fail with import errors**

Solution:
```bash
pip install -r requirements-dev.txt
python3 -m pytest tests_and_validation/ -v
```

---

## SECTION 7: QUICK REFERENCE COMMANDS

**Demo Dashboard:**
```bash
python3 demo_dashboard/main.py
```

**Production Dashboard:**
```bash
bash scripts_and_tools/launch_dashboard.sh
```

**Edge Server:**
```bash
bash scripts_and_tools/launch_edge_server.sh
```

**Recorder:**
```bash
bash scripts_and_tools/launch_recorder.sh
```

**Run All Tests:**
```bash
python3 -m pytest tests_and_validation/ -v
```

**Run Specific Test:**
```bash
python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
```

**Check Health:**
```bash
curl http://localhost:8080/health
```

**View Logs:**
```bash
tail -f logs/*.log
```

---

## SECTION 8: QUICK START WORKFLOW EXAMPLES

### Example 1: Record ROS2 Topics for ML Training

1. Start the system:
   ```bash
   bash scripts_and_tools/run_demo_dashboard.sh
   ```

2. Create a new session:
   - Click "➕ New Session"
   - Enter name: "ml_training_data"

3. Start recording:
   - Click "▶️ Start Recording"

4. Let it record:
   - Wait for 2-5 minutes to collect data

5. Stop recording:
   - Click "⏹️ Stop Recording"

6. Export for ML:
   - Click "💾 Export Data"
   - Select: Parquet + HDF5
   - Files ready at: `/exports/data/`

7. Upload to cloud:
   - Click "☁️ Sync to Cloud"
   - Data synced to S3/cloud storage

### Example 2: Monitor System Performance

1. Open demo dashboard:
   ```bash
   python3 demo_dashboard/main.py
   ```

2. Click "📈 Metrics" tab

3. Monitor:
   - Data Transfer Rate (MB/s)
   - Message Rate (Hz)
   - Buffer Occupancy (%)
   - CPU & Memory Usage

4. Check "📝 Logs" for events

5. View "⚠️ Alerts" for issues

6. Refresh with "🔄 Refresh" button

---

## SECTION 12: KEYBOARD SHORTCUTS

**Navigation:**
- Tab Key - Switch between tabs
- Ctrl+Tab - Cycle through tabs

**Application:**
- F5 - Refresh all data
- Ctrl+Q - Quit application
- Alt+F4 - Close window

---

## SECTION 13: PRODUCTION DEPLOYMENT CHECKLIST

### Problem: Qt Platform Plugin Error

**Error Message:**
```
Could not find the Qt platform plugin "wayland" in "..."
Could not load the Qt platform plugin "xcb" ...
Aborted (core dumped)
```

**Solution:**
```bash
# Remove opencv-python which conflicts with Qt
pip uninstall -y opencv-python

# Install headless version
pip install opencv-python-headless

# Retry dashboard
python3 demo_dashboard/main.py
```

### Problem: Connection Refused (Port 8080/8000)

**Error Message:**
```
Failed to connect to http://localhost:8080
Connection refused
```

**Solution:**
```bash
# Check if server is running
netstat -tuln | grep 8000

# Start edge server if not running
python3 -m uvicorn edge_server:app --port 8000

# Verify connection
curl http://localhost:8000/health
```

### Problem: Dashboard Won't Start

**Error Message:**
```
No module named 'PyQt5'
ImportError: cannot import name 'PyQt5'
```

**Solution:**
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python3 -c "import PyQt5; print('✅ PyQt5 installed')"
```

### Problem: No Display Server

**Error Message:**
```
Could not connect to display
DISPLAY is not set
```

**Solution:**
```bash
# Option 1: Use demo dashboard (works without display)
python3 demo_dashboard/main.py

# Option 2: Use X11 forwarding
DISPLAY=:0 python3 -m dashboard_pyqt5.main

# Option 3: Use virtual display (xvfb)
xvfb-run python3 demo_dashboard/main.py
```

### Problem: Memory Usage Too High

**Solution:**
```bash
# Reduce update frequency
# Edit config.yaml and change update_interval from 1000 to 5000

# Or reduce mock data size in demo_dashboard/mock_data.py
# Lower SESSION_COUNT, ALERT_COUNT, etc.
```

### Problem: Tests Failing

**Solution:**
```bash
# Run individual test
python3 -m pytest tests_and_validation/UI_FUNCTIONALITY_TEST.py -v

# Run with verbose output
python3 -m pytest tests_and_validation/ -vv

# Run specific test
python3 -m pytest tests_and_validation/DEMO_DASHBOARD_UI_TEST.py::test_name
```

---

## SECTION 11: PRODUCTION DEPLOYMENT CHECKLIST

**✅ Pre-Deployment:**
- ☐ Python 3.10+ installed
- ☐ All dependencies installed
- ☐ Configuration files reviewed
- ☐ Test suite passing (159+ tests)
- ☐ Logs directory writable
- ☐ Storage path accessible

**✅ System Setup:**
- ☐ Edge server running on port 8080
- ☐ Recorder configured for ROS2 topics
- ☐ Dashboard server URL configured
- ☐ Firewall rules allowing connections

**✅ Testing:**
- ☐ Full system test successful
- ☐ Load test (multiple sessions)
- ☐ Failover test
- ☐ Recovery test

---

## 📚 Documentation Files

- `docs/API.md` - API endpoints documentation
- `docs/DASHBOARD_FEATURES.md` - Feature overview
- `docs/DEPLOYMENT.md` - Deployment guide
- `README.md` - Project overview
- `FINAL_SYSTEM_REPORT.md` - Latest system status
- `PROJECT_COMPLETION.md` - Completion report

---

## 🚀 Quick Start Commands

**For First-Time Users (Demo):**
```bash
python3 demo_dashboard/main.py
```

**For Production Setup:**
```bash
# Terminal 1
bash scripts_and_tools/launch_edge_server.sh

# Terminal 2
bash scripts_and_tools/launch_dashboard.sh
```

**For Full System Validation:**
```bash
python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
python3 tests_and_validation/END_TO_END_WORKFLOW_TEST.py
python3 tests_and_validation/SYSTEM_VALIDATION.py
```

---

**That's it! You're ready to go! 🎉**

For more help, check the documentation in the `docs/` folder or review test output from the validation suite.
