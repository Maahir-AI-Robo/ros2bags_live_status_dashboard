# PyQt5 Live ROS2 Recording Dashboard

**Professional-grade desktop application for real-time recording control, metrics visualization, and advanced analytics.**

## 🎯 Overview

The PyQt5 Dashboard is a comprehensive desktop application that provides:

- **🎬 Real-Time Recording Control** - Start/stop/pause recording with live feedback
- **📊 Live Metrics Visualization** - 4-panel charts with message rate, throughput, buffer, and upload speed
- **🎥 Topic Stream Visualization** - Camera feed display, point cloud viewer, and sensor data
- **📈 Advanced Analytics** - Performance analysis, latency tracking, resource monitoring
- **⚠️ System Alerts** - Real-time notifications for warnings, errors, and anomalies
- **📝 Event Logging** - Searchable logs with filtering and export
- **🗂️ File Browser** - Storage management and segment inspection
- **🎨 Multiple Themes** - Dark (default), Light, Solarized, High Contrast
- **🔌 Extensible Plugin System** - Add custom panels and features

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [User Interface](#user-interface)
- [Features](#features)
- [Configuration](#configuration)
- [Plugins & Extensibility](#plugins)
- [Troubleshooting](#troubleshooting)

## 🚀 Installation

### Prerequisites

```bash
# Python 3.9+
python3 --version

# ROS2 (if recording ROS2 topics)
source /opt/ros/humble/setup.bash
```

### Install Dependencies

```bash
cd ros2-recorder

# Using pip
pip install -r requirements.txt

# Or using conda
conda create -n ros2-dashboard
conda activate ros2-dashboard
conda install pyqt5 pyqtgraph opencv-python numpy pandas
```

### Start Dashboard

```bash
# From project root
python dashboard_pyqt5/main.py

# Or using script
cd dashboard_pyqt5 && python main.py
```

## 🎯 Quick Start

### 1. Launch Dashboard

```bash
python dashboard_pyqt5/main.py
```

### 2. Create Recording Session

- Click **➕ New Session** (top right)
- Enter session name in the header
- Select topic discovery mode (Auto or Manual)

### 3. Start Recording

- Click **▶ Start** in toolbar
- Monitor metrics in real-time
- Topic stream appears in main area

### 4. Monitor Status

- **Green ●** = Recording active
- **Orange ●** = Recording paused
- **Gray ●** = Recording stopped

### 5. Stop & Sync

- Click **⏹ Stop** to end recording
- Click **☁️ Sync Now** to upload to cloud
- Check upload progress in alerts panel

## 🖥️ User Interface

### Layout Overview

```
┌─────────────────────────────────────────────────────┐
│  Toolbar: [▶ Start] [⏸ Pause] [⏹ Stop] [☁️ Sync]   │
├─────────────────────────────────────────────────────┤
│ Recording Controls │ Session Tab Area │ Live Metrics│
│   Compression     │  - Charts        │  - CPU      │
│   Buffer Size     │  - Timeline      │  - Memory   │
│   Encryption      │  - Visualizer    │  - Disk     │
├─────────────────────────────────────────────────────┤
│ Event Logs (searchable)                             │
├─────────────────────────────────────────────────────┤
│ Status Bar: [Ready] [Sessions: 2] [Storage: 10/100GB]
└─────────────────────────────────────────────────────┘
```

### Main Components

#### 1. **Toolbar** (Top)
- **▶ Start** - Begin recording
- **⏸ Pause** - Pause current session
- **⏹ Stop** - Stop recording
- **☁️ Sync Now** - Trigger cloud sync
- **🌙 Theme** - Toggle theme (Ctrl+T)
- **➕ New Session** - Create new tab
- **🔄 Refresh** - Update all data

#### 2. **Left Dock - Recording Controls**
- Compression selector (zstd, lz4, none)
- Buffer size configuration
- Encryption toggle
- Topic filters

#### 3. **Center Area - Session Tabs**
- Topic stream visualizer (camera/image feed)
- Real-time metrics charts (4 panels)
- Segment timeline with upload status
- Session header with duration/rate

#### 4. **Right Dock - Analytics**
- Live metrics panel
- System alerts
- Resource usage (CPU, RAM, Disk I/O)
- Network health

#### 5. **Bottom - Event Logs**
- Timestamped log entries
- Color-coded by level (error, warning, info)
- Search and filter
- Export button

## ✨ Features

### 1. Real-Time Metrics Charts

**Four synchronized charts automatically updating every second:**

- **Message Rate (Hz)** - Cyan line showing messages/second
- **Throughput (MB/s)** - Green line showing data rate
- **Buffer Occupancy (%)** - Yellow line (0-100%)
- **Upload Speed (Mbps)** - Magenta line for cloud sync

**Controls:**
- ⏸ Pause Charts - Freeze display
- 🗑 Clear - Reset data
- 📈 Zoom - Toggle zoom mode
- Linked X-axes for synchronized navigation

### 2. Topic Stream Visualization

**Display live camera/sensor data:**

```
[Topic Selector] [⏸ Pause] [🔍+] [🔍-] [⛶ Fullscreen]

┌──────────────────────────────┐
│                              │
│     Camera Feed Display      │
│     (raw or compressed)      │
│                              │
└──────────────────────────────┘
```

- Toggle between raw and compressed frames
- Zoom in/out with mouse wheel
- Pan with click and drag
- Fullscreen mode for focus

### 3. Segment Timeline

**Horizontal timeline showing recorded segments:**

```
|====[Seg1 - 15MB]===|    |====[Seg2 - 22MB]===|
            ↑                         ↑
         Green: Uploaded         Orange: Pending
```

- Color coding: Green (uploaded), Orange (pending)
- Size labels on each segment
- Click segment for details
- Scroll for long sessions

### 4. System Alerts Dashboard

**Real-time notifications with severity levels:**

| Severity | Color | Examples |
|----------|-------|----------|
| 🔴 Error | Red | Buffer overflow, disk full |
| 🟠 Warning | Orange | High CPU, network latency |
| 🔵 Info | Blue | Sync started, topic discovered |

### 5. Advanced Analytics

**Performance insights:**

- Per-topic message latency and jitter
- Message drop rate detection
- Top 5 slowest topics
- Top 5 largest data streams
- Resource utilization trends

### 6. File Browser

**Storage management interface:**

- Hierarchical view of segments and manifests
- Sort by name, size, date modified
- Double-click to open location
- Select multiple for batch operations

### 7. Event Logs

**Searchable, filterable logs:**

- Timestamp, source, message, level
- Color-coded by severity
- Regex search support
- Filter by session or topic
- Export to text/CSV file

## ⚙️ Configuration

### Dashboard Config File

Create `~/.ros2dashboard/config.yaml`:

```yaml
dashboard:
  server_url: "http://localhost:8080"
  update_interval_ms: 1000
  
  ui:
    theme: "dark"           # dark, light, solarized, high_contrast
    auto_fullscreen: false
    remember_layout: true
  
  data:
    max_chart_points: 300   # 5 minutes at 1 Hz
    log_history_lines: 5000
    
  features:
    enable_camera_feed: true
    enable_3d_pointcloud: false
    enable_analytics: true
    enable_plugins: true
```

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl+R | Start recording |
| Ctrl+P | Pause recording |
| Ctrl+S | Stop recording |
| Ctrl+T | Toggle theme |
| Ctrl+L | Focus logs |
| Ctrl+F | Find/filter |
| Ctrl+E | Export session |
| Ctrl+Q | Quit |

### Theme Selection

Access via **🌙 Theme** button or menu:

1. **Dark** (Default)
   - Easy on eyes
   - Professional appearance
   - Optimized for monitoring stations

2. **Light**
   - Bright background
   - High contrast text
   - Suitable for daylight

3. **Solarized**
   - Precision color scheme
   - Low contrast fatigue
   - Designed by Ethan Schoonover

4. **High Contrast**
   - Maximum accessibility
   - WCAG AAA compliant
   - For visually impaired users

## 🔌 Plugins & Extensibility

### Plugin Framework

Create custom panels by implementing `DashboardPlugin`:

```python
from dashboard_pyqt5.plugins.base import DashboardPlugin
from PyQt5.QtWidgets import QWidget, QLabel

class MyCustomPlugin(DashboardPlugin):
    """Custom analysis panel"""
    
    def get_name(self) -> str:
        return "My Analysis Panel"
    
    def get_widget(self) -> QWidget:
        widget = QWidget()
        widget.layout().addWidget(QLabel("Custom Content"))
        return widget
    
    def on_load(self):
        print("Plugin loaded!")
    
    def on_unload(self):
        print("Plugin unloaded!")
```

### Plugin Locations

Drop plugins in:
```
dashboard_pyqt5/plugins/
├── my_plugin.py
├── analysis_panel.py
└── custom_visualizer.py
```

### Built-in Plugin Examples

1. **ML Anomaly Detector** - Detect unusual patterns
2. **Performance Analyzer** - Detailed latency analysis
3. **Data Exporter** - Export to various formats
4. **Config Editor** - Live config editing

## 📊 Analytics & Monitoring

### Performance Metrics

Dashboard tracks:

- **Message Latency** - Time from capture to buffer
- **Jitter** - Latency variance
- **Drop Rate** - Lost messages (%)
- **Throughput** - Bytes/sec per topic
- **CPU Usage** - Recorder process
- **Memory Usage** - Heap size (MB)
- **Disk I/O** - Read/write speed

### Resource Monitoring

Real-time system stats:

```
CPU: 12.5% | Memory: 256 MB / 8 GB | Disk I/O: 45 MB/s ↓ 23 MB/s ↑
```

### Network Health

- **Ping Latency** - ms to cloud server
- **Packet Loss** - % of lost packets
- **Bandwidth** - Upload/download speed
- **Connectivity** - ✓ Online / ✗ Offline

## 📤 Data Export

### Export Formats

1. **ROS Bag 2** - Native ROS2 format
2. **ZIP Archive** - Compressed segments
3. **Parquet** - ML-ready columnar format
4. **HDF5** - Scientific data format
5. **CSV** - Tabular export
6. **PDF Report** - Summary document

### Export Process

```bash
# Via GUI
Right-click session → Export → Select format

# Via API
curl -X POST http://localhost:8080/api/v1/sessions/{id}/export \
  -H "format: rosbag2"
```

## 🐛 Troubleshooting

### Dashboard Won't Start

```bash
# Check Python version
python3 --version  # Should be 3.9+

# Check PyQt5 installation
python -c "import PyQt5; print(PyQt5.__version__)"

# Check dependencies
pip install -r requirements.txt --upgrade

# Run with verbose logging
PYTHONVERBOSE=1 python dashboard_pyqt5/main.py
```

### Server Connection Issues

```bash
# Check if server is running
curl http://localhost:8080/health

# Check server URL in config
cat ~/.ros2dashboard/config.yaml | grep server_url

# Try different port
# Edit config: server_url: "http://localhost:8081"
```

### Metrics Not Updating

```bash
# Check API connectivity
curl http://localhost:8080/api/v1/sessions

# Verify recording is active
curl http://localhost:8080/api/v1/sessions | jq '.[] | .status'

# Check update interval in config
cat ~/.ros2dashboard/config.yaml | grep update_interval
```

### High CPU Usage

```bash
# Reduce chart update frequency
# Edit config: update_interval_ms: 2000

# Reduce chart history
# Edit config: max_chart_points: 150

# Pause charts when not monitoring
# Click ⏸ Pause Charts button
```

### Memory Issues

```bash
# Reduce log history
# Edit config: log_history_lines: 1000

# Clear chart data
# Click 🗑 Clear button in charts

# Disable 3D visualization
# Edit config: enable_3d_pointcloud: false
```

## 🔧 Advanced Usage

### Command Line Interface

```bash
# Start with specific theme
python dashboard_pyqt5/main.py --theme dark

# Connect to remote server
python dashboard_pyqt5/main.py --server http://10.0.0.5:8080

# Use custom config
python dashboard_pyqt5/main.py --config /path/to/config.yaml

# Verbose logging
python dashboard_pyqt5/main.py --verbose
```

### Programmatic Control

```python
from dashboard_pyqt5.api import EdgeServerClient

client = EdgeServerClient("http://localhost:8080")

# Start recording
client.recorder_control("START", "my-session")

# Get session metrics
session = client.get_session("my-session")
print(f"Throughput: {session['metrics']['throughput_mbps']} MB/s")

# Trigger sync
client.trigger_sync(session_id="my-session", force=True)
```

### Custom Theming

Create custom theme in `dashboard_pyqt5/themes/custom.py`:

```python
from dashboard_pyqt5.themes.colors import ThemeColors

MY_THEME = ThemeColors(
    primary="#ff6b6b",
    secondary="#4ecdc4",
    background="#2d3436",
    surface="#636e72",
    on_surface="#f9f9f9",
    accent="#ffeaa7",
    error="#d63031",
    warning="#fdcb6e",
    success="#00b894"
)
```

## 📞 Support & Resources

| Need | Resource |
|------|----------|
| Getting Started | [QUICKSTART.md](../QUICKSTART.md) |
| API Reference | [API.md](../API.md) |
| Deployment Guide | [DEPLOYMENT.md](../DEPLOYMENT.md) |
| Main README | [readme.md](../readme.md) |

## 📝 License

MIT License - See LICENSE file for details

---

**Version:** 1.0.0  
**Status:** ✅ Production Ready  
**Last Updated:** 2025-10-22
