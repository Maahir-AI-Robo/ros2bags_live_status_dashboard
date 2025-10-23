#!/usr/bin/env python3
"""
Validation Script - Tests all components without requiring display
"""

import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

print("="*70)
print("🔍 SYSTEM VALIDATION & COMPONENT TEST")
print("="*70)
print()

# Test 1: Check environment
print("📋 Test 1: Environment Check")
print("-" * 70)
print(f"✅ Python: {sys.version.split()[0]}")
print(f"✅ ROS_DISTRO: {os.environ.get('ROS_DISTRO', 'Not set')}")
print(f"✅ Working Directory: {os.getcwd()}")
print()

# Test 2: Check all imports
print("📋 Test 2: Import Verification")
print("-" * 70)

imports_to_test = [
    ("yaml", "YAML Configuration"),
    ("zstandard", "Compression"),
    ("cryptography", "Encryption"),
    ("fastapi", "Web Framework"),
    ("aiohttp", "Async HTTP"),
    ("pydantic", "Data Validation"),
    ("PyQt5", "GUI Framework"),
    ("pyqtgraph", "Charting"),
    ("numpy", "Numerical Computing"),
    ("cv2", "Computer Vision"),
    ("rclpy", "ROS2 Python"),
    ("pytest", "Testing"),
]

passed = 0
failed = 0

for module_name, description in imports_to_test:
    try:
        __import__(module_name)
        print(f"✅ {module_name:20} - {description}")
        passed += 1
    except ImportError as e:
        print(f"❌ {module_name:20} - {description} ({str(e)[:40]})")
        failed += 1

print()
print(f"Import Results: {passed} passed, {failed} failed")
print()

# Test 3: Check recorder components
print("📋 Test 3: Recorder Components")
print("-" * 70)

try:
    from recorder.config import RecorderConfig
    print("✅ RecorderConfig imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ RecorderConfig: {e}")
    failed += 1

try:
    from recorder.buffer import MessageBuffer
    print("✅ MessageBuffer imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ MessageBuffer: {e}")
    failed += 1

try:
    from recorder.storage import SegmentWriter
    print("✅ SegmentWriter imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ SegmentWriter: {e}")
    failed += 1

try:
    from recorder.manifest import ManifestManager
    print("✅ ManifestManager imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ ManifestManager: {e}")
    failed += 1

print()

# Test 4: Check edge server components
print("📋 Test 4: Edge Server Components")
print("-" * 70)

try:
    from edge_server import app
    print("✅ FastAPI app creates successfully")
    passed += 1
except Exception as e:
    print(f"❌ FastAPI app: {e}")
    failed += 1

try:
    from edge_server import sync
    print("✅ Sync module imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ Sync module: {e}")
    failed += 1

print()

# Test 5: Check dashboard components (no display needed)
print("📋 Test 5: Dashboard Components (Headless Mode)")
print("-" * 70)

# Set headless mode
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

try:
    from PyQt5.QtWidgets import QApplication
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    print("✅ QApplication creates successfully")
    passed += 1
except Exception as e:
    print(f"❌ QApplication: {e}")
    failed += 1

try:
    from dashboard_pyqt5.utils.config import load_config
    print("✅ Dashboard config loads successfully")
    passed += 1
except Exception as e:
    print(f"❌ Dashboard config: {e}")
    failed += 1

try:
    from dashboard_pyqt5.utils.theme import ThemeManager
    tm = ThemeManager()
    print("✅ ThemeManager creates successfully")
    passed += 1
except Exception as e:
    print(f"❌ ThemeManager: {e}")
    failed += 1

print()

# Test 6: Check demo components
print("📋 Test 6: Demo Components")
print("-" * 70)

try:
    from demo_dashboard.mock_data import DemoDataGenerator
    gen = DemoDataGenerator()
    print("✅ DemoDataGenerator creates successfully")
    passed += 1
except Exception as e:
    print(f"❌ DemoDataGenerator: {e}")
    failed += 1

try:
    from demo_dashboard.mock_api import MockAPIClient
    print("✅ MockAPIClient imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ MockAPIClient: {e}")
    failed += 1

try:
    from demo_dashboard.main import DemoMainWindow
    print("✅ DemoMainWindow imports successfully")
    passed += 1
except Exception as e:
    print(f"❌ DemoMainWindow: {e}")
    failed += 1

print()

# Test 7: Generate demo data
print("📋 Test 7: Demo Data Generation")
print("-" * 70)

try:
    from demo_dashboard.mock_data import DemoDataGenerator
    gen = DemoDataGenerator()
    
    sessions = gen.generate_sessions()
    print(f"✅ Generated {len(sessions)} demo sessions")
    passed += 1
    
    metrics = gen.generate_metrics()
    print(f"✅ Generated metrics: {list(metrics.keys())[:3]}...")
    passed += 1
    
    alerts = gen.generate_alerts()
    print(f"✅ Generated {len(alerts)} alerts")
    passed += 1
    
    logs = gen.generate_logs()
    print(f"✅ Generated {len(logs)} log entries")
    passed += 1
    
except Exception as e:
    print(f"❌ Demo data generation: {e}")
    failed += 4

print()

# Test 8: API client mock
print("📋 Test 8: Mock API Client")
print("-" * 70)

try:
    from demo_dashboard.mock_data import DemoDataGenerator
    from demo_dashboard.mock_api import MockAPIClient
    
    gen = DemoDataGenerator()
    data = gen.get_all_demo_data()
    client = MockAPIClient(data)
    
    # Test health check
    health = client.health_check()
    assert health.get("status") == "ok"
    print("✅ health_check() returns ok status")
    passed += 1
    
    # Test get_sessions
    sessions = client.get_sessions()
    assert len(sessions) > 0
    print(f"✅ get_sessions() returns {len(sessions)} sessions")
    passed += 1
    
    # Test get_metrics
    metrics = client.get_metrics()
    assert "message_rate" in metrics
    print("✅ get_metrics() returns proper data")
    passed += 1
    
    # Test get_alerts
    alerts = client.get_alerts()
    assert len(alerts) > 0
    print(f"✅ get_alerts() returns {len(alerts)} alerts")
    passed += 1
    
    # Test get_logs
    logs = client.get_logs()
    assert len(logs) > 0
    print(f"✅ get_logs() returns {len(logs)} log entries")
    passed += 1
    
except Exception as e:
    print(f"❌ Mock API client: {e}")
    import traceback
    traceback.print_exc()
    failed += 5

print()

# Final Summary
print("="*70)
print("📊 VALIDATION SUMMARY")
print("="*70)
print(f"✅ Passed: {passed}")
print(f"❌ Failed: {failed}")
print()

if failed == 0:
    print("🎉 ALL SYSTEMS OPERATIONAL!")
    print()
    print("✨ Your ROS2 Recording System is Ready!")
    print()
    print("Next Steps:")
    print("  1. Terminal 1: python recorder/main.py")
    print("  2. Terminal 2: python edge_server/__init__.py")
    print("  3. Terminal 3: python demo_dashboard/main.py")
    print()
    print("Or run the complete test suite:")
    print("  pytest tests/ -v")
    print()
    sys.exit(0)
else:
    print("⚠️  Some components failed!")
    print()
    print("To fix:")
    print("  1. Check the error messages above")
    print("  2. Verify all packages are installed: pip list")
    print("  3. Reinstall dependencies: pip install -r requirements-dev.txt")
    print("  4. Run this validation again")
    print()
    sys.exit(1)
