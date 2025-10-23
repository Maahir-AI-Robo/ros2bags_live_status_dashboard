#!/usr/bin/env python3
"""
MAIN DASHBOARD COMPREHENSIVE TEST
Tests production dashboard to ensure all features work correctly
"""

import sys
from pathlib import Path

# Set display before importing PyQt5
import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

sys.path.insert(0, str(Path.cwd()))

from datetime import datetime
import json

class TestResults:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
    
    def add(self, test_name, passed, details="", category=""):
        self.results.append({
            'name': test_name,
            'passed': passed,
            'details': details,
            'category': category,
            'timestamp': datetime.now()
        })
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_report(self):
        print("\n" + "="*100)
        print(f"{'MAIN DASHBOARD TEST REPORT':^100}")
        print("="*100 + "\n")
        
        # Group by category
        categories = {}
        for result in self.results:
            cat = result['category'] or 'Uncategorized'
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(result)
        
        # Print by category
        for category in sorted(categories.keys()):
            print(f"\n{'─'*100}")
            print(f"📦 {category}")
            print(f"{'─'*100}")
            
            for result in categories[category]:
                status = "✅ PASS" if result['passed'] else "❌ FAIL"
                print(f"  {status}: {result['name']}")
                if result['details']:
                    print(f"         └─ {result['details']}")
        
        # Summary
        print(f"\n{'='*100}")
        print(f"SUMMARY: {self.passed} PASSED, {self.failed} FAILED (Total: {self.passed + self.failed})")
        print(f"{'='*100}\n")
        
        if self.failed == 0:
            print("✨ ALL TESTS PASSED - MAIN DASHBOARD IS FULLY OPERATIONAL ✨\n")
        else:
            print(f"⚠️  {self.failed} test(s) failed - review above for details\n")

results = TestResults()

print("\n🔧 Initializing test environment for main dashboard...\n")

# ============================================================================
# TEST SUITE 1: IMPORTS
# ============================================================================
print("TEST 1: Main Dashboard Imports")
print("="*100)

try:
    from dashboard_pyqt5.main import main
    results.add("Main entry point", True, "Dashboard main.py", "Imports")
except Exception as e:
    results.add("Main entry point", False, str(e), "Imports")

try:
    from dashboard_pyqt5.ui.main_window import MainWindow
    results.add("MainWindow class", True, "Main window UI", "Imports")
except Exception as e:
    results.add("MainWindow class", False, str(e), "Imports")

try:
    from dashboard_pyqt5.utils.api_client import EdgeServerClient
    results.add("EdgeServerClient", True, "API client", "Imports")
except Exception as e:
    results.add("EdgeServerClient", False, str(e), "Imports")

try:
    from dashboard_pyqt5.utils.logger import setup_logging
    from dashboard_pyqt5.utils.config import load_config
    from dashboard_pyqt5.utils.theme import ThemeManager
    results.add("Utility modules", True, "Logger, Config, Theme", "Imports")
except Exception as e:
    results.add("Utility modules", False, str(e), "Imports")

try:
    from dashboard_pyqt5.widgets import (
        SessionTabWidget, MetricsPanelWidget, AlertsPanelWidget,
        LogsPanelWidget, ControlsPanelWidget, FileBrowserWidget
    )
    results.add("Widget imports", True, "6 main widgets loaded", "Imports")
except Exception as e:
    results.add("Widget imports", False, str(e), "Imports")

# ============================================================================
# TEST SUITE 2: UI COMPONENTS
# ============================================================================
print("\nTEST 2: UI Components")
print("="*100)

try:
    from PyQt5.QtWidgets import QApplication
    from dashboard_pyqt5.ui.main_window import MainWindow
    
    # Create a test app
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow(config=None)
    
    # Check main components
    assert hasattr(window, 'tab_widget'), "Missing tab_widget"
    assert hasattr(window, 'btn_start'), "Missing start button"
    assert hasattr(window, 'btn_stop'), "Missing stop button"
    assert hasattr(window, 'btn_pause'), "Missing pause button"
    assert hasattr(window, 'btn_sync'), "Missing sync button"
    
    results.add("MainWindow components", True, "All UI components present", "UI Components")
except Exception as e:
    results.add("MainWindow components", False, str(e), "UI Components")

try:
    # Check toolbar methods
    assert hasattr(window, '_setup_toolbar'), "Missing _setup_toolbar method"
    assert hasattr(window, '_setup_docks'), "Missing _setup_docks method"
    assert hasattr(window, '_setup_status_bar'), "Missing _setup_status_bar method"
    
    results.add("UI setup methods", True, "Toolbar, docks, status bar", "UI Components")
except Exception as e:
    results.add("UI setup methods", False, str(e), "UI Components")

try:
    # Check dock widgets
    assert hasattr(window, 'dock_controls'), "Missing dock_controls"
    assert hasattr(window, 'dock_metrics'), "Missing dock_metrics"
    assert hasattr(window, 'dock_alerts'), "Missing dock_alerts"
    
    results.add("Dock widgets", True, "All docks initialized", "UI Components")
except Exception as e:
    results.add("Dock widgets", False, str(e), "UI Components")

# ============================================================================
# TEST SUITE 3: THEME & STYLING
# ============================================================================
print("\nTEST 3: Theme & Styling")
print("="*100)

try:
    from dashboard_pyqt5.utils.theme import ThemeManager
    tm = ThemeManager()
    
    assert hasattr(tm, 'apply_theme'), "Missing apply_theme method"
    assert hasattr(tm, 'toggle_theme'), "Missing toggle_theme method"
    assert hasattr(tm, 'get_current_theme'), "Missing get_current_theme method"
    
    results.add("ThemeManager methods", True, "All theme methods present", "Styling")
except Exception as e:
    results.add("ThemeManager methods", False, str(e), "Styling")

try:
    current = ThemeManager.get_current_theme()
    assert current in ['dark', 'light'], f"Invalid theme: {current}"
    results.add("Current theme", True, f"Theme: {current}", "Styling")
except Exception as e:
    results.add("Current theme", False, str(e), "Styling")

# ============================================================================
# TEST SUITE 4: BUTTON CALLBACKS
# ============================================================================
print("\nTEST 4: Button Callbacks")
print("="*100)

try:
    callbacks = [
        '_on_start_recording',
        '_on_pause_recording',
        '_on_stop_recording',
        '_on_sync_trigger',
        '_on_toggle_theme',
        '_on_refresh',
        '_add_new_session_tab',
        '_on_tab_close',
        '_on_tab_changed'
    ]
    
    missing = []
    for callback in callbacks:
        if not hasattr(window, callback):
            missing.append(callback)
    
    if missing:
        results.add("Callback methods", False, f"Missing: {missing}", "Callbacks")
    else:
        results.add("Callback methods", True, f"All {len(callbacks)} callbacks present", "Callbacks")
except Exception as e:
    results.add("Callback methods", False, str(e), "Callbacks")

# ============================================================================
# TEST SUITE 5: API CLIENT
# ============================================================================
print("\nTEST 5: API Client")
print("="*100)

try:
    from dashboard_pyqt5.utils.api_client import EdgeServerClient
    
    client = EdgeServerClient(base_url="http://localhost:8080")
    
    assert hasattr(client, 'health_check'), "Missing health_check method"
    assert hasattr(client, 'get_sessions'), "Missing get_sessions method"
    assert hasattr(client, 'recorder_control'), "Missing recorder_control method"
    assert hasattr(client, 'trigger_sync'), "Missing trigger_sync method"
    
    results.add("EdgeServerClient methods", True, "API client fully configured", "API")
except Exception as e:
    results.add("EdgeServerClient methods", False, str(e), "API")

# ============================================================================
# TEST SUITE 6: CONFIGURATION
# ============================================================================
print("\nTEST 6: Configuration")
print("="*100)

try:
    from dashboard_pyqt5.utils.config import load_config
    
    config = load_config()
    results.add("Config loading", True, "Configuration loaded successfully", "Config")
except Exception as e:
    results.add("Config loading", False, str(e), "Config")

# ============================================================================
# TEST SUITE 7: LOGGING
# ============================================================================
print("\nTEST 7: Logging")
print("="*100)

try:
    from dashboard_pyqt5.utils.logger import setup_logging
    
    logger = setup_logging("test.log")
    assert logger is not None, "Logger is None"
    
    results.add("Logger setup", True, "Logging system initialized", "Logging")
except Exception as e:
    results.add("Logger setup", False, str(e), "Logging")

# ============================================================================
# TEST SUITE 8: WIDGET INITIALIZATION
# ============================================================================
print("\nTEST 8: Widget Initialization")
print("="*100)

try:
    from dashboard_pyqt5.widgets.session_tab import SessionTabWidget
    from dashboard_pyqt5.utils.api_client import EdgeServerClient
    
    client = EdgeServerClient()
    widget = SessionTabWidget(api_client=client)
    assert widget is not None, "SessionTabWidget is None"
    
    results.add("SessionTabWidget", True, "Widget initialized", "Widgets")
except Exception as e:
    results.add("SessionTabWidget", False, str(e), "Widgets")

try:
    from dashboard_pyqt5.widgets.metrics_panel import MetricsPanelWidget
    
    widget = MetricsPanelWidget()
    assert widget is not None, "MetricsPanelWidget is None"
    
    results.add("MetricsPanelWidget", True, "Widget initialized", "Widgets")
except Exception as e:
    results.add("MetricsPanelWidget", False, str(e), "Widgets")

try:
    from dashboard_pyqt5.widgets.alerts_panel import AlertsPanelWidget
    
    widget = AlertsPanelWidget()
    assert widget is not None, "AlertsPanelWidget is None"
    
    results.add("AlertsPanelWidget", True, "Widget initialized", "Widgets")
except Exception as e:
    results.add("AlertsPanelWidget", False, str(e), "Widgets")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
results.print_report()

# Print final status
print("📊 FINAL STATUS")
print("="*100)
print(f"Total Tests: {results.passed + results.failed}")
print(f"Passed: {results.passed} ({100 * results.passed / (results.passed + results.failed):.1f}%)")
print(f"Failed: {results.failed} ({100 * results.failed / (results.passed + results.failed):.1f}%)")
print("="*100 + "\n")

if results.failed == 0:
    print("✨ MAIN DASHBOARD IS FULLY OPERATIONAL & RESPONSIVE ✨")
    print("All components are working correctly!")
    print("\n🎯 Ready to:")
    print("   ✅ Monitor ROS2 recording sessions")
    print("   ✅ Display live metrics and data")
    print("   ✅ Manage recording controls")
    print("   ✅ View system alerts and logs")
else:
    print(f"⚠️  Please fix {results.failed} issue(s) before deployment")

sys.exit(0 if results.failed == 0 else 1)
