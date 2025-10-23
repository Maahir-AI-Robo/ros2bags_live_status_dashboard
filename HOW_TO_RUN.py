#!/usr/bin/env python3
"""
ROS2 Recording Dashboard - Complete How to Run Guide

This guide provides step-by-step instructions for running both the demo
and production dashboards, with all features and workflows.
"""

HOW_TO_RUN_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║         🎯 ROS2 Recording Dashboard - How to Run Guide 🎯                  ║
║                                                                            ║
║              Complete Instructions for Demo & Production Setups            ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝


═══════════════════════════════════════════════════════════════════════════════
 SECTION 1: PREREQUISITES & SETUP
═══════════════════════════════════════════════════════════════════════════════

1.1 System Requirements
────────────────────────────────────────────────────────────────────────────

✅ Python 3.10+
✅ PyQt5 (GUI framework)
✅ FastAPI & Uvicorn (for edge server)
✅ Linux/macOS/Windows with display server
✅ 2GB RAM minimum
✅ 1GB free disk space

1.2 Installation Steps
────────────────────────────────────────────────────────────────────────────

Step 1: Clone or navigate to repository
    $ cd /path/to/ros2bags_live_recorder_status

Step 2: Create virtual environment (recommended)
    $ python3 -m venv venv
    $ source venv/bin/activate  # On Windows: venv\\Scripts\\activate

Step 3: Install dependencies
    $ pip install -r requirements.txt
    $ pip install -r requirements-dev.txt  # For testing

Step 4: Verify installation
    $ python3 -c "import PyQt5; print('✅ PyQt5 installed')"
    $ python3 -c "import fastapi; print('✅ FastAPI installed')"
    $ python3 -c "import pytest; print('✅ pytest installed')"


═══════════════════════════════════════════════════════════════════════════════
 SECTION 2: RUNNING THE DEMO DASHBOARD
═══════════════════════════════════════════════════════════════════════════════

2.1 Quick Start (Recommended for First-Time Users)
────────────────────────────────────────────────────────────────────────────

RUN WITH SHELL SCRIPT:
    $ ./scripts_and_tools/run_demo_dashboard.sh

OR DIRECTLY WITH PYTHON:
    $ python3 demo_dashboard/main.py

Expected Output:
    ✅ Demo dashboard launched successfully
    [GUI window opens with demo data]

What You'll See:
    📊 Dashboard tab with live metrics visualization
    📁 Sessions tab with 3 sample recording sessions
    📈 Metrics tab with historical performance graphs
    ⚠️  Alerts tab with system notifications
    📝 Logs tab with event history
    📡 Topics tab with ROS2 topic information


2.2 Demo Dashboard Features
────────────────────────────────────────────────────────────────────────────

🎮 Recording Controls:
    ▶️  Start Recording       - Begin capturing ROS2 topics
    ⏸️  Pause Recording       - Temporarily stop recording
    ⏹️  Stop Recording        - End recording session and save data

📁 Session Management:
    ➕ New Session          - Create a new recording session
    📂 Open Session         - Load an existing session
    
📊 Data Operations:
    ☁️  Sync to Cloud        - Upload data to cloud storage
    💾 Export Data          - Export in multiple formats (HDF5, Parquet, ROS Bag 2, CSV)
    
⚙️  Utilities:
    🔄 Refresh              - Reload all data
    ⚙️  Settings             - Configure dashboard preferences


2.3 Using the Demo Dashboard
────────────────────────────────────────────────────────────────────────────

WORKFLOW: Creating and Recording a Session

1. Click "➕ New Session"
   → Enter session name: "my_recording_session"
   → Click "Create Session"

2. Click "▶️  Start Recording"
   → System shows: "Recording started - capturing ROS2 topics"
   → Status shows: "Recording" in green
   → Data rate and metrics start updating

3. Monitor Data:
   → Watch metrics update in real-time
   → View live topic data in "Topics" tab
   → Check system alerts for any issues

4. Stop Recording:
   → Click "⏹️  Stop Recording"
   → System saves data: "Data saved and ready for upload"
   → Status shows: "Idle"

5. Export Data:
   → Click "💾 Export Data"
   → Select formats: HDF5, Parquet, ROS Bag 2
   → System exports to /exports/data/
   → Status: "Ready for machine learning pipelines"

6. Sync to Cloud:
   → Click "☁️  Sync to Cloud"
   → System uploads with encryption
   → Status: "Sync complete"


2.4 Keyboard Shortcuts (Demo Dashboard)
────────────────────────────────────────────────────────────────────────────

Standard shortcuts work in PyQt5 applications:
    F5 or Ctrl+R   - Refresh data
    Ctrl+Q         - Close application
    Ctrl+W         - Close tab/window


═══════════════════════════════════════════════════════════════════════════════
 SECTION 3: RUNNING THE PRODUCTION DASHBOARD
═══════════════════════════════════════════════════════════════════════════════

3.1 Quick Start (Production Setup)
────────────────────────────────────────────────────────────────────────────

WITH SHELL SCRIPT:
    $ ./scripts_and_tools/launch_dashboard.sh

OR DIRECTLY:
    $ python3 -c "
    import sys
    from PyQt5.QtWidgets import QApplication
    from dashboard_pyqt5.ui.main_window import MainWindow
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
    "

Expected Output:
    ✅ Production dashboard initialized
    ✅ Connected to edge server
    [GUI window opens with production features]


3.2 Production Dashboard Features
────────────────────────────────────────────────────────────────────────────

All demo features PLUS:

🎨 Advanced UI:
    🌙 Theme Toggle          - Switch between dark/light themes
    📌 Dockable Panels        - Rearrange UI components
    🔧 Flexible Layout        - Customize your workspace

🎯 Session Tabs:
    Multiple recording sessions in separate tabs
    Close tabs to manage multiple sessions
    Switch between sessions instantly

📊 Live Monitoring:
    Real-time metrics updates
    Live alerts and notifications
    Event log streaming
    Network connectivity status

🔌 Edge Server Integration:
    Direct API connection to edge server
    Real-time data synchronization
    Multi-client support


3.3 Running with Edge Server (Recommended)
────────────────────────────────────────────────────────────────────────────

TERMINAL 1: Start Edge Server
    $ ./scripts_and_tools/launch_edge_server.sh
    
    OR:
    $ python3 edge_server/sync.py
    
    Expected Output:
        ✅ Edge Server initialized
        ✅ FastAPI app running on http://localhost:8080
        ✅ Metrics endpoint: /metrics
        ✅ Ready for client connections

TERMINAL 2: Start Dashboard
    $ ./scripts_and_tools/launch_dashboard.sh
    
    Expected Output:
        ✅ Dashboard initialized
        ✅ Connected to edge server: http://localhost:8080
        [Dashboard GUI opens and connects to server]

TERMINAL 3 (Optional): Start Recorder
    $ ./scripts_and_tools/launch_recorder.sh
    
    Expected Output:
        ✅ Recorder initialized
        ✅ Listening for ROS2 topics
        ✅ Ready to record


3.4 Using the Production Dashboard
────────────────────────────────────────────────────────────────────────────

KEY DIFFERENCES FROM DEMO:

✨ Production features:
    • Multiple session tabs (open multiple simultaneously)
    • Live dockable panels for metrics, alerts, logs
    • Direct connection to recording system
    • Real-time synchronization
    • Advanced analytics dashboard

WORKFLOW: Production Recording Session

1. Start the system (edge server + recorder)
   Terminal 1: $ ./launch_edge_server.sh
   Terminal 2: $ ./launch_recorder.sh
   Terminal 3: $ ./launch_dashboard.sh

2. Create Session Tab
   → Click "➕ New Session"
   → This creates a new tab with session-specific controls
   → Each tab is independent with its own state

3. Configure & Start Recording
   → Click "▶️  Start" in toolbar
   → Recorder connects to ROS2 and starts capturing topics
   → Dashboard updates in real-time

4. Monitor Live Data
   → View metrics panel (right dock)
   → Check alerts (right panel)
   → Browse event logs (bottom panel)
   → Browse file storage (left panel)

5. Export & Sync
   → Click "📥 Export" for data export
   → Click "☁️  Sync Now" for cloud upload
   → Both use edge server for data transfer


═══════════════════════════════════════════════════════════════════════════════
 SECTION 4: RUNNING TESTS & VALIDATION
═══════════════════════════════════════════════════════════════════════════════

4.1 Test Suite Overview
────────────────────────────────────────────────────────────────────────────

Available test suites:
    • UI_FUNCTIONALITY_TEST.py      - Button and UI connectivity tests (63 tests)
    • END_TO_END_WORKFLOW_TEST.py   - Complete workflow validation (39 tests)
    • DASHBOARD_COMPREHENSIVE_TEST.py - Dashboard feature tests (51 tests)
    • FEATURE_PARITY_TEST.py        - Feature comparison tests
    • SYSTEM_VALIDATION.py          - Full system validation


4.2 Running Individual Tests
────────────────────────────────────────────────────────────────────────────

UI Functionality Test (63 tests):
    $ python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
    
    Tests:
        ✅ API methods functionality
        ✅ Button callbacks (demo & main)
        ✅ Tab creation methods
        ✅ Data consistency
        ✅ Button signal connections
        ✅ Data structure validity
        ✅ Feature parity
        ✅ Callback implementation

End-to-End Workflow Test (39 tests):
    $ python3 tests_and_validation/END_TO_END_WORKFLOW_TEST.py
    
    Tests:
        ✅ Dashboard startup
        ✅ Data loading
        ✅ Recording control workflow
        ✅ Session management
        ✅ Data export/sync
        ✅ UI customization
        ✅ Tab structure
        ✅ Data integrity
        ✅ Feature parity
        ✅ Complete user scenario


Comprehensive Dashboard Test (51 tests):
    $ python3 tests_and_validation/DASHBOARD_COMPREHENSIVE_TEST.py
    
    Tests:
        ✅ API methods
        ✅ Button callbacks
        ✅ Data consistency
        ✅ Dashboard tabs
        ✅ Data structures
        ✅ Data tables
        ✅ Edge server
        ✅ Menu/toolbar
        ✅ Responsiveness


Feature Parity Test:
    $ python3 tests_and_validation/FEATURE_PARITY_TEST.py
    
    Compares:
        ✅ Tabs between dashboards
        ✅ Buttons and actions
        ✅ Code callbacks
        ✅ Data handling


System Validation:
    $ python3 tests_and_validation/SYSTEM_VALIDATION.py
    
    Validates:
        ✅ Demo dashboard
        ✅ UI components
        ✅ Recorder system
        ✅ Edge server
        ✅ Real-time updates
        ✅ Callbacks


4.3 Running All Tests
────────────────────────────────────────────────────────────────────────────

RUN ALL TESTS:
    $ python3 -m pytest tests_and_validation/ -v

Expected Summary:
    63 UI tests        → ✅ PASS (100%)
    39 E2E tests       → ✅ PASS (100%)
    51 Dashboard tests → ✅ PASS (100%)
    6 Feature tests    → ✅ PASS (100%)
    
    Total: 159+ tests passing


═══════════════════════════════════════════════════════════════════════════════
 SECTION 5: RUNNING WITH DOCKER (OPTIONAL)
═══════════════════════════════════════════════════════════════════════════════

5.1 Build Docker Images
────────────────────────────────────────────────────────────────────────────

BUILD RECORDER IMAGE:
    $ docker build -f Dockerfile.recorder -t ros2-recorder:latest .

BUILD EDGE SERVER IMAGE:
    $ docker build -f Dockerfile.edge_server -t ros2-edge-server:latest .

BUILD DASHBOARD IMAGE:
    $ docker build -f dashboard/Dockerfile -t ros2-dashboard:latest .


5.2 Run with Docker Compose
────────────────────────────────────────────────────────────────────────────

FULL SYSTEM WITH DOCKER COMPOSE:
    $ docker-compose up -d
    
    Services:
        ✅ Recorder service
        ✅ Edge server service
        ✅ Dashboard service
        ✅ Nginx reverse proxy

ACCESS DASHBOARD:
    Web: http://localhost:80
    API: http://localhost:8080


═══════════════════════════════════════════════════════════════════════════════
 SECTION 6: TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

6.1 Common Issues
────────────────────────────────────────────────────────────────────────────

ISSUE: "No display server" error
SOLUTION:
    $ export DISPLAY=:0  # Set display variable
    $ python3 demo_dashboard/main.py
    
    Or use Xvfb for headless systems:
    $ xvfb-run python3 demo_dashboard/main.py

ISSUE: "PyQt5 not found"
SOLUTION:
    $ pip install PyQt5
    $ pip install PyQt5-sip

ISSUE: "Port 8080 already in use"
SOLUTION:
    $ lsof -i :8080  # Find process using port
    $ kill -9 <PID>   # Kill process
    $ python3 edge_server/sync.py

ISSUE: Dashboard won't connect to edge server
SOLUTION:
    1. Verify edge server is running: http://localhost:8080/health
    2. Check firewall: sudo ufw allow 8080
    3. Check config: config/edge_server_config.yaml

ISSUE: Tests fail with import errors
SOLUTION:
    $ pip install -r requirements-dev.txt
    $ python3 -m pytest tests_and_validation/ -v


6.2 Debug Mode
────────────────────────────────────────────────────────────────────────────

RUN DEMO WITH DEBUG LOGGING:
    $ PYTHONPATH=/path/to/project python3 -u demo_dashboard/main.py

CHECK LOGS:
    $ tail -f logs/demo_dashboard.log
    $ tail -f logs/edge_server.log
    $ tail -f logs/recorder.log


═══════════════════════════════════════════════════════════════════════════════
 SECTION 7: KEYBOARD SHORTCUTS & UI TIPS
═══════════════════════════════════════════════════════════════════════════════

7.1 Demo Dashboard Shortcuts
────────────────────────────────────────────────────────────────────────────

Navigation:
    Tab Key         - Switch between tabs
    Ctrl+Tab        - Cycle through tabs
    Ctrl+W          - Close tab (demo: N/A, production: close session tab)

Application:
    F5              - Refresh all data
    Ctrl+Q          - Quit application
    Alt+F4          - Close window


7.2 UI Tips
────────────────────────────────────────────────────────────────────────────

✨ Dashboard Tab:
    • Shows real-time status and metrics
    • Progress bars indicate storage and upload status
    • Color-coded status indicators

✨ Sessions Tab:
    • Click row to select/load session
    • Shows session duration, topics, and data size
    • Sort by column header

✨ Metrics Tab:
    • View performance graphs (if PyQtChart available)
    • See CPU, memory, throughput metrics
    • Data rate shown in MB/s

✨ Alerts Tab:
    • Red = ERROR (requires attention)
    • Orange = WARNING (monitor situation)
    • Green = INFO (normal operation)

✨ Dockable Panels (Production):
    • Right-click dock title to undock
    • Drag docks to rearrange
    • Tabify docks for compact view


═══════════════════════════════════════════════════════════════════════════════
 SECTION 8: ADVANCED CONFIGURATION
═══════════════════════════════════════════════════════════════════════════════

8.1 Configuration Files
────────────────────────────────────────────────────────────────────────────

RECORDER CONFIGURATION:
    File: config/recorder_config.yaml
    
    Example settings:
        recorder:
          buffering:
            per_topic_max_size_mb: 100
            global_max_size_mb: 2048
            flush_interval_seconds: 30
          storage:
            compression: zstd        # zstd, lz4, none
            compression_level: 10    # 1-22 for zstd
            encryption_enabled: true
          discovery:
            mode: auto               # auto, manual, category


EDGE SERVER CONFIGURATION:
    File: config/edge_server_config.yaml
    
    Example settings:
        edge_server:
          port: 8080
          host: 0.0.0.0
          workers: 4
          sync:
            batch_size: 100
            timeout_seconds: 30


DASHBOARD CONFIGURATION:
    File: config/dashboard_config.yaml
    
    Example settings:
        dashboard:
          server_url: http://localhost:8080
          auto_refresh: true
          refresh_interval_ms: 500
          theme: dark


8.2 Environment Variables
────────────────────────────────────────────────────────────────────────────

KEY ENVIRONMENT VARIABLES:

    RECORDER_CONFIG        - Path to recorder config file
    EDGE_SERVER_CONFIG     - Path to edge server config file
    DASHBOARD_SERVER_URL   - Edge server URL (http://localhost:8080)
    PYTHONUNBUFFERED      - Set to 1 for real-time logging
    LOG_LEVEL             - DEBUG, INFO, WARNING, ERROR

EXAMPLE:
    $ export PYTHONUNBUFFERED=1
    $ export LOG_LEVEL=DEBUG
    $ python3 demo_dashboard/main.py


═══════════════════════════════════════════════════════════════════════════════
 SECTION 9: QUICK REFERENCE COMMANDS
═══════════════════════════════════════════════════════════════════════════════

DEMO DASHBOARD:
    $ python3 demo_dashboard/main.py

PRODUCTION DASHBOARD:
    $ python3 -c "from PyQt5.QtWidgets import QApplication; from dashboard_pyqt5.ui.main_window import MainWindow; import sys; app = QApplication(sys.argv); w = MainWindow(); w.show(); sys.exit(app.exec_())"

EDGE SERVER:
    $ python3 edge_server/sync.py

RECORDER:
    $ python3 recorder/main.py

RUN ALL TESTS:
    $ python3 -m pytest tests_and_validation/ -v

RUN SPECIFIC TEST:
    $ python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py

CHECK HEALTH:
    $ curl http://localhost:8080/health

VIEW LOGS:
    $ tail -f logs/*.log


═══════════════════════════════════════════════════════════════════════════════
 SECTION 10: QUICK START SCRIPTS
═══════════════════════════════════════════════════════════════════════════════

All scripts are in: scripts_and_tools/

RUN DEMO (fastest way to get started):
    $ bash scripts_and_tools/run_demo_dashboard.sh

RUN WITH SETUP:
    $ bash scripts_and_tools/setup_dashboard.sh
    $ bash scripts_and_tools/launch_dashboard.sh

RUN FULL SYSTEM:
    Terminal 1: $ bash scripts_and_tools/launch_edge_server.sh
    Terminal 2: $ bash scripts_and_tools/launch_recorder.sh
    Terminal 3: $ bash scripts_and_tools/launch_dashboard.sh

RUN VALIDATION:
    $ python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
    $ python3 tests_and_validation/END_TO_END_WORKFLOW_TEST.py
    $ python3 tests_and_validation/SYSTEM_VALIDATION.py


═══════════════════════════════════════════════════════════════════════════════
 SECTION 11: WORKFLOW EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

11.1 Example: Record ROS2 Topics for ML Training
────────────────────────────────────────────────────────────────────────────

1. Start the system:
   $ bash scripts_and_tools/run_demo_dashboard.sh

2. Create a new session:
   Click "➕ New Session" → Enter name: "ml_training_data"

3. Start recording:
   Click "▶️  Start Recording"

4. Let it record:
   Wait for 2-5 minutes to collect data

5. Stop recording:
   Click "⏹️  Stop Recording"

6. Export for ML:
   Click "💾 Export Data"
   Select: Parquet + HDF5
   → Files ready at: /exports/data/

7. Upload to cloud:
   Click "☁️  Sync to Cloud"
   → Data synced to S3/cloud storage


11.2 Example: Monitor System Performance
────────────────────────────────────────────────────────────────────────────

1. Open demo dashboard:
   $ python3 demo_dashboard/main.py

2. Click "📈 Metrics" tab

3. Monitor:
   • Data Transfer Rate (MB/s)
   • Message Rate (Hz)
   • Buffer Occupancy (%)
   • CPU & Memory Usage

4. Check "📝 Logs" for events

5. View "⚠️  Alerts" for issues

6. Refresh with "🔄 Refresh" button


═══════════════════════════════════════════════════════════════════════════════
 SECTION 12: PRODUCTION DEPLOYMENT CHECKLIST
═══════════════════════════════════════════════════════════════════════════════

✅ Pre-Deployment:
   ☐ Python 3.10+ installed
   ☐ All dependencies installed
   ☐ Configuration files reviewed
   ☐ Test suite passing (159+ tests)
   ☐ Logs directory writable
   ☐ Storage path accessible

✅ System Setup:
   ☐ Edge server running on port 8080
   ☐ Recorder configured for ROS2 topics
   ☐ Dashboard server URL configured
   ☐ Firewall rules allowing connections

✅ Data:
   ☐ Local storage path available
   ☐ Cloud storage credentials configured
   ☐ Encryption keys secured
   ☐ Backup strategy in place

✅ Monitoring:
   ☐ Logs being collected
   ☐ Health checks enabled
   ☐ Alerts configured
   ☐ Metrics exposed for monitoring

✅ Testing:
   ☐ Full system test successful
   ☐ Load test (multiple sessions)
   ☐ Failover test
   ☐ Recovery test


═══════════════════════════════════════════════════════════════════════════════
 SUPPORT & DOCUMENTATION
═══════════════════════════════════════════════════════════════════════════════

📚 Documentation Files:
   • docs/API.md                    - API endpoints documentation
   • docs/DASHBOARD_FEATURES.md     - Feature overview
   • docs/DEPLOYMENT.md             - Deployment guide
   • README.md                      - Project overview
   • config/recorder_config.yaml.example  - Config template

🔍 Check Status:
   • FINAL_SYSTEM_REPORT.md         - Latest system status
   • PROJECT_COMPLETION.md          - Completion report
   • SYSTEM_VERIFICATION.txt        - Verification results

🎬 Getting Help:
   1. Check logs: tail -f logs/*.log
   2. Run tests: python3 tests_and_validation/UI_FUNCTIONALITY_TEST.py
   3. Check docs: ls docs/
   4. Review config: cat config/*.yaml


═══════════════════════════════════════════════════════════════════════════════

That's it! You're ready to go! 🚀

Quick command to get started:
    $ python3 demo_dashboard/main.py

Or run with production setup:
    $ bash scripts_and_tools/launch_dashboard.sh

Questions? Check the docs folder or review the test output!

═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(HOW_TO_RUN_GUIDE)
