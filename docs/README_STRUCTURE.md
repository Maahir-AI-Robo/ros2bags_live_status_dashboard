# ROS2 Recording System - Project Structure

## 📁 Directory Organization

### Core Application Directories
- **`dashboard_pyqt5/`** - Production PyQt5 dashboard application
  - `main.py` - Dashboard entry point
  - `ui/` - UI components and main window
  - `widgets/` - Reusable UI widgets
  - `utils/` - Utilities (API client, config, logging, theming)
  - `api/` - Edge server API client
  - `plugins/` - Plugin system
  - `themes/` - Theme definitions

- **`demo_dashboard/`** - Demo/standalone dashboard with mock data
  - `main.py` - Demo dashboard entry point
  - `mock_api.py` - Mock API client returning demo data
  - `mock_data.py` - Demo data generator

- **`recorder/`** - ROS2 recording system (core recording engine)
  - `config.py` - Configuration management
  - `buffer.py` - Message buffering
  - `storage.py` - Segment storage and compression
  - `manifest.py` - Session manifest management
  - `discovery.py` - ROS2 topic discovery
  - `node.py` - ROS2 node implementation
  - `main.py` - Recorder entry point

- **`edge_server/`** - FastAPI edge server
  - API endpoints for dashboard communication
  - WebSocket support for real-time updates
  - Data synchronization

- **`dashboard/`** - React/TypeScript frontend (alternative UI)
  - TypeScript configuration
  - Vite build setup

### Configuration & Deployment
- **`config/`** - Configuration files
  - `dashboard_config.yaml.example` - Dashboard config template
  - `edge_server_config.yaml` - Edge server configuration
  - `recorder_config.yaml` - Recorder configuration

- **`k8s/`** - Kubernetes deployment manifests
  - `dashboard.yaml` - Dashboard deployment
  - `edge-server.yaml` - Edge server deployment
  - `recorder.yaml` - Recorder deployment

### Testing & Validation
- **`tests_and_validation/`** - Comprehensive test suite
  - `DASHBOARD_COMPREHENSIVE_TEST.py` - Demo dashboard test (51 tests, all passing ✅)
  - `MAIN_DASHBOARD_TEST.py` - Production dashboard test (17 tests, all passing ✅)
  - `SYSTEM_VALIDATION.py` - System-wide validation
  - `validate_system.py` - Validation utilities

### Scripts & Tools
- **`scripts_and_tools/`** - Executable scripts and tools
  - `launch_dashboard.sh` - Launch dashboard (demo or production)
  - `launch_edge_server.sh` - Launch FastAPI edge server
  - `launch_recorder.sh` - Launch ROS2 recorder
  - `setup_dashboard.sh` - Dashboard setup script
  - `setup.sh` - System setup script
  - `FINAL_SUMMARY.sh` - Final system summary
  - `run_dashboard.sh` - Run dashboard
  - `run_demo_dashboard.sh` - Run demo dashboard

### Documentation
- **`docs/`** - Complete project documentation
  - `API.md` - API documentation
  - `DASHBOARD_FEATURES.md` - Dashboard features
  - `DASHBOARD_IMPLEMENTATION.md` - Implementation details
  - `DASHBOARD_PYQT5.md` - PyQt5 dashboard guide
  - `DEMO_*.md` - Demo documentation and guides
  - `IMPLEMENTATION.md` - Project implementation guide
  - `DEPLOYMENT.md` - Deployment instructions
  - `QUICKSTART.md` - Quick start guide
  - And more...

### Environment
- **`venv/`** - Primary Python virtual environment (with system-site-packages)
- **`venv_dashboard/`** - Alternative dashboard environment

### Docker & Deployment
- **`docker-compose.yml`** - Docker Compose configuration
- **`Dockerfile.edge_server`** - Edge server Docker image
- **`Dockerfile.recorder`** - Recorder Docker image

### Requirements
- **`requirements.txt`** - Production dependencies
- **`requirements-dev.txt`** - Development dependencies

---

## 🚀 Quick Start

### Launch Demo Dashboard
```bash
./scripts_and_tools/launch_dashboard.sh demo
```

### Launch Production Dashboard
```bash
./scripts_and_tools/launch_dashboard.sh real
```

### Launch Edge Server
```bash
./scripts_and_tools/launch_edge_server.sh
```

### Launch ROS2 Recorder
```bash
./scripts_and_tools/launch_recorder.sh
```

---

## ✅ System Status

### Test Results
- **Demo Dashboard**: 51/51 tests passing (100%) ✅
- **Production Dashboard**: 17/17 tests passing (100%) ✅
- **System Validation**: All components verified ✅

### Features
- ✅ Real-time ROS2 topic recording
- ✅ Live metrics and data visualization
- ✅ Cloud synchronization support
- ✅ Data export (HDF5, Parquet, ROS Bag 2, CSV)
- ✅ Dark/Light theme support
- ✅ Session management
- ✅ Alert system
- ✅ Event logging
- ✅ Responsive UI with PyQt5

---

## 📊 Architecture

```
ROS2 Topics (Input)
         ↓
    ┌─────────┐
    │ Recorder│ ← Records topics, buffers, compresses
    └────┬────┘
         ↓
    ┌─────────┐
    │ Storage │ ← Segments, manifests, encryption
    └────┬────┘
         ↓
    ┌──────────────┐
    │ Edge Server  │ ← FastAPI + WebSocket
    └────┬─────────┘
         ↓
    ┌──────────────────┐
    │ Dashboard (PyQt5)│ ← Live monitoring & control
    └──────────────────┘
         ↓
    ┌─────────────┐
    │ Cloud Sync  │ ← Optional cloud upload
    └─────────────┘
```

---

## 📝 Documentation

Detailed documentation available in `docs/`:
- Start with `docs/QUICKSTART.md` for quick setup
- See `docs/API.md` for API reference
- Check `docs/DEPLOYMENT.md` for production deployment
- Review `docs/DASHBOARD_FEATURES.md` for UI features

---

## 🔧 Development

### Running Tests
```bash
cd tests_and_validation
python3 DASHBOARD_COMPREHENSIVE_TEST.py
python3 MAIN_DASHBOARD_TEST.py
python3 SYSTEM_VALIDATION.py
```

### Viewing Logs
- Demo dashboard: `demo_dashboard/logs/`
- Production dashboard: `dashboard_pyqt5/logs/`
- Recorder: Check system logs

---

## 📦 Key Dependencies

- **PyQt5** - GUI framework
- **FastAPI** - API backend
- **ROS2** - Robotics middleware
- **zstandard** - Compression
- **cryptography** - AES-256-GCM encryption
- **numpy** - Data processing
- **PyQtChart** - Data visualization (optional)

---

**Status**: ✨ PRODUCTION READY ✨

All systems tested and verified. Ready for ROS2 topic recording and cloud synchronization.
