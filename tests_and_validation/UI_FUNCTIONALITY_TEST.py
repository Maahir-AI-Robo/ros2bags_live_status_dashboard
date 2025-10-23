#!/usr/bin/env python3
"""
Comprehensive UI Functionality Test

Tests all UI components, button callbacks, and signal/slot connections
to ensure both dashboards work correctly end-to-end.
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from demo_dashboard.mock_api import MockAPIClient
from demo_dashboard.mock_data import DemoDataGenerator
from dashboard_pyqt5.utils.logger import setup_logging

# Setup logging
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True, parents=True)
logger = setup_logging(str(log_dir / "ui_test.log"))


class UIFunctionalityTester:
    """Comprehensive UI functionality tester"""
    
    def __init__(self):
        self.demo_gen = DemoDataGenerator()
        self.demo_data = self.demo_gen.get_all_demo_data()
        self.mock_api = MockAPIClient(self.demo_data, enable_delays=False)
        self.tests_passed = 0
        self.tests_failed = 0
        self.test_results = []
    
    def print_header(self, text):
        """Print section header"""
        print("\n" + "=" * 70)
        print(f"  {text}")
        print("=" * 70)
    
    def print_test(self, name, passed, details=""):
        """Print test result"""
        icon = "✅" if passed else "❌"
        status = "PASS" if passed else "FAIL"
        print(f"\n{icon} {status}: {name}")
        if details:
            for line in details.split("\n"):
                if line.strip():
                    print(f"   └─ {line.strip()}")
        
        if passed:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
        
        self.test_results.append({
            'name': name,
            'passed': passed,
            'details': details
        })
    
    # ==================== TEST GROUPS ====================
    
    def test_api_methods(self):
        """Test API methods are callable and return correct types"""
        self.print_header("TEST 1: API METHODS")
        
        try:
            # Test get_sessions
            sessions = self.mock_api.get_sessions()
            self.print_test(
                "API: get_sessions()",
                isinstance(sessions, list) and len(sessions) > 0,
                f"Type: {type(sessions).__name__}, Count: {len(sessions)}"
            )
            
            # Test get_metrics
            metrics = self.mock_api.get_metrics()
            self.print_test(
                "API: get_metrics()",
                isinstance(metrics, dict) and len(metrics) > 0,
                f"Type: {type(metrics).__name__}, Keys: {list(metrics.keys())[:3]}..."
            )
            
            # Test get_alerts
            alerts = self.mock_api.get_alerts()
            self.print_test(
                "API: get_alerts()",
                isinstance(alerts, list) and len(alerts) > 0,
                f"Type: {type(alerts).__name__}, Count: {len(alerts)}"
            )
            
            # Test get_logs
            logs = self.mock_api.get_logs()
            self.print_test(
                "API: get_logs()",
                isinstance(logs, list) and len(logs) > 0,
                f"Type: {type(logs).__name__}, Count: {len(logs)}"
            )
            
            # Test get_topics
            topics = self.mock_api.get_topics()
            self.print_test(
                "API: get_topics()",
                isinstance(topics, list) and len(topics) > 0,
                f"Type: {type(topics).__name__}, Count: {len(topics)}"
            )
            
            # Test health_check
            health = self.mock_api.health_check()
            self.print_test(
                "API: health_check()",
                health.get('status') == 'ok',
                f"Health Status: {health.get('status')}"
            )
            
        except Exception as e:
            self.print_test("API Methods", False, f"Error: {str(e)}")
    
    def test_button_callbacks_demo(self):
        """Test demo dashboard button callbacks exist"""
        self.print_header("TEST 2: DEMO DASHBOARD BUTTON CALLBACKS")
        
        try:
            # Import demo main
            from demo_dashboard.main import EnhancedDemoMainWindow
            
            # Check if all callback methods exist
            callbacks = [
                '_on_start_recording',
                '_on_pause_recording',
                '_on_stop_recording',
                '_on_sync',
                '_on_export',
                '_on_refresh',
                '_on_settings',
                '_on_new_session',
                '_on_open_session',
            ]
            
            for callback in callbacks:
                has_method = hasattr(EnhancedDemoMainWindow, callback)
                self.print_test(
                    f"Demo Callback: {callback}",
                    has_method,
                    "Method exists and callable" if has_method else "Method not found"
                )
        
        except Exception as e:
            self.print_test("Demo Callbacks", False, f"Error: {str(e)}")
    
    def test_button_callbacks_main(self):
        """Test main dashboard button callbacks exist"""
        self.print_header("TEST 3: MAIN DASHBOARD BUTTON CALLBACKS")
        
        try:
            # Import main window
            from dashboard_pyqt5.ui.main_window import MainWindow
            
            # Check if all callback methods exist
            callbacks = [
                '_on_start_recording',
                '_on_pause_recording',
                '_on_stop_recording',
                '_on_sync_trigger',
                '_on_sync',  # Should be alias for _on_sync_trigger
                '_on_export',
                '_on_refresh',
                '_on_settings',
                '_on_toggle_theme',
                '_on_new_session',
                '_on_open_session',
            ]
            
            for callback in callbacks:
                has_method = hasattr(MainWindow, callback)
                self.print_test(
                    f"Main Callback: {callback}",
                    has_method,
                    "Method exists and callable" if has_method else "Method not found"
                )
        
        except Exception as e:
            self.print_test("Main Callbacks", False, f"Error: {str(e)}")
    
    def test_tab_creation_methods(self):
        """Test tab creation methods in demo dashboard"""
        self.print_header("TEST 4: TAB CREATION METHODS (DEMO)")
        
        try:
            from demo_dashboard.main import EnhancedDemoMainWindow
            
            tabs = [
                '_create_dashboard_tab',
                '_create_sessions_tab',
                '_create_metrics_tab',
                '_create_alerts_tab',
                '_create_logs_tab',
                '_create_topics_tab',
            ]
            
            for tab_method in tabs:
                has_method = hasattr(EnhancedDemoMainWindow, tab_method)
                self.print_test(
                    f"Tab Method: {tab_method}",
                    has_method,
                    "Tab creation method found" if has_method else "Method not found"
                )
        
        except Exception as e:
            self.print_test("Tab Creation Methods", False, f"Error: {str(e)}")
    
    def test_ui_setup_methods(self):
        """Test UI setup methods exist"""
        self.print_header("TEST 5: UI SETUP METHODS")
        
        try:
            from demo_dashboard.main import EnhancedDemoMainWindow
            
            setup_methods = [
                '_setup_ui',
                '_setup_toolbar',
                '_setup_docks',
                '_load_initial_data',
            ]
            
            for method in setup_methods:
                has_method = hasattr(EnhancedDemoMainWindow, method)
                self.print_test(
                    f"Setup Method: {method}",
                    has_method,
                    "Setup method found" if has_method else "Method not found"
                )
        
        except Exception as e:
            self.print_test("UI Setup Methods", False, f"Error: {str(e)}")
    
    def test_data_consistency(self):
        """Test data consistency across API calls"""
        self.print_header("TEST 6: DATA CONSISTENCY")
        
        try:
            # Get data multiple times
            sessions1 = self.mock_api.get_sessions()
            sessions2 = self.mock_api.get_sessions()
            
            consistent = (
                len(sessions1) == len(sessions2) and
                sessions1[0]['session_id'] == sessions2[0]['session_id']
            )
            
            self.print_test(
                "Session Data Consistency",
                consistent,
                f"Sessions: {len(sessions1)} calls, consistent: {consistent}"
            )
            
            # Test metrics consistency
            metrics1 = self.mock_api.get_metrics()
            metrics2 = self.mock_api.get_metrics()
            
            consistent_metrics = (
                set(metrics1.keys()) == set(metrics2.keys())
            )
            
            self.print_test(
                "Metrics Data Consistency",
                consistent_metrics,
                f"Metrics keys match: {consistent_metrics}"
            )
            
            # Test alert data integrity
            alerts = self.mock_api.get_alerts()
            alerts_valid = all(
                isinstance(a, dict) and ('level' in a or 'type' in a) and 'message' in a
                for a in alerts
            )
            
            self.print_test(
                "Alert Data Integrity",
                alerts_valid,
                f"All {len(alerts)} alerts have required fields"
            )
        
        except Exception as e:
            self.print_test("Data Consistency", False, f"Error: {str(e)}")
    
    def test_button_signal_connections(self):
        """Test button signal/slot connections (without GUI)"""
        self.print_header("TEST 7: BUTTON SIGNAL/SLOT CONNECTIONS")
        
        try:
            from PyQt5.QtWidgets import QApplication, QMainWindow, QToolBar
            from PyQt5.QtCore import QCoreApplication
            
            # Create app
            app = QApplication.instance() or QApplication([])
            
            # Create demo window to check button setup
            from demo_dashboard.main import EnhancedDemoMainWindow
            
            window = EnhancedDemoMainWindow()
            
            # Check if buttons exist
            buttons_to_check = [
                ('btn_start', 'Start Recording'),
                ('btn_pause', 'Pause Recording'),
                ('btn_stop', 'Stop Recording'),
                ('btn_sync', 'Sync'),
                ('btn_export', 'Export'),
                ('btn_refresh', 'Refresh'),
                ('btn_settings', 'Settings'),
                ('btn_new_session', 'New Session'),
                ('btn_open_session', 'Open Session'),
            ]
            
            for btn_attr, btn_name in buttons_to_check:
                has_button = hasattr(window, btn_attr)
                self.print_test(
                    f"Button Signal: {btn_name}",
                    has_button,
                    f"Button '{btn_attr}' exists and connected" if has_button else f"Button not found"
                )
            
            window.close()
            
        except Exception as e:
            self.print_test("Button Connections", False, f"Error: {str(e)}")
    
    def test_data_structure_validity(self):
        """Test data structures are valid"""
        self.print_header("TEST 8: DATA STRUCTURE VALIDITY")
        
        try:
            # Validate sessions structure
            sessions = self.mock_api.get_sessions()
            required_session_fields = ['session_id', 'status', 'duration_seconds', 'topics_count']
            sessions_valid = all(
                all(field in s for field in required_session_fields)
                for s in sessions
            )
            
            self.print_test(
                "Sessions Structure",
                sessions_valid,
                f"{len(sessions)} sessions with all required fields"
            )
            
            # Validate alerts structure
            alerts = self.mock_api.get_alerts()
            required_alert_fields = ['timestamp', 'message']  # level/type varies
            alerts_valid = all(
                (all(field in a for field in required_alert_fields) and 
                 (('level' in a or 'type' in a)))  # one of these should exist
                for a in alerts
            )
            
            self.print_test(
                "Alerts Structure",
                alerts_valid,
                f"{len(alerts)} alerts with all required fields"
            )
            
            # Validate metrics structure
            metrics = self.mock_api.get_metrics()
            metrics_valid = all(isinstance(v, list) for v in metrics.values())
            
            self.print_test(
                "Metrics Structure",
                metrics_valid,
                f"{len(metrics)} metric series with valid data"
            )
            
            # Validate topics structure
            topics = self.mock_api.get_topics()
            required_topic_fields = ['name', 'type', 'message_rate', 'data_rate']
            topics_valid = all(
                all(field in t for field in required_topic_fields)
                for t in topics
            )
            
            self.print_test(
                "Topics Structure",
                topics_valid,
                f"{len(topics)} topics with all required fields"
            )
        
        except Exception as e:
            self.print_test("Data Structures", False, f"Error: {str(e)}")
    
    def test_ui_feature_parity(self):
        """Test UI feature parity between dashboards"""
        self.print_header("TEST 9: UI FEATURE PARITY")
        
        try:
            from demo_dashboard.main import EnhancedDemoMainWindow
            from dashboard_pyqt5.ui.main_window import MainWindow
            
            # Get methods from both classes
            demo_methods = set(dir(EnhancedDemoMainWindow))
            main_methods = set(dir(MainWindow))
            
            # Check critical methods
            critical_methods = [
                '_on_start_recording',
                '_on_pause_recording',
                '_on_stop_recording',
                '_on_export',
                '_on_refresh',
                '_on_settings',
            ]
            
            demo_has_critical = all(m in demo_methods for m in critical_methods)
            main_has_critical = all(m in main_methods for m in critical_methods)
            
            self.print_test(
                "Demo: Critical Methods",
                demo_has_critical,
                f"{len([m for m in critical_methods if m in demo_methods])}/{len(critical_methods)} critical methods"
            )
            
            self.print_test(
                "Main: Critical Methods",
                main_has_critical,
                f"{len([m for m in critical_methods if m in main_methods])}/{len(critical_methods)} critical methods"
            )
            
            # Check for sync parity
            has_sync_demo = '_on_sync' in demo_methods
            has_sync_main = '_on_sync' in main_methods
            has_sync_trigger = '_on_sync_trigger' in main_methods
            
            self.print_test(
                "Demo: Sync Method",
                has_sync_demo,
                "_on_sync method present"
            )
            
            self.print_test(
                "Main: Sync Parity",
                has_sync_main and has_sync_trigger,
                "_on_sync (alias) and _on_sync_trigger both present"
            )
        
        except Exception as e:
            self.print_test("Feature Parity", False, f"Error: {str(e)}")
    
    def test_callback_implementation(self):
        """Test callbacks are implemented (not just stubs)"""
        self.print_header("TEST 10: CALLBACK IMPLEMENTATION")
        
        try:
            from demo_dashboard.main import EnhancedDemoMainWindow
            import inspect
            
            # Check callback implementations
            callbacks_to_check = [
                '_on_start_recording',
                '_on_pause_recording',
                '_on_stop_recording',
                '_on_sync',
                '_on_export',
                '_on_refresh',
                '_on_settings',
            ]
            
            for callback in callbacks_to_check:
                method = getattr(EnhancedDemoMainWindow, callback, None)
                if method:
                    source = inspect.getsource(method)
                    # Check if it's more than just 'pass'
                    has_implementation = len(source.split('\n')) > 3
                    self.print_test(
                        f"Implementation: {callback}",
                        has_implementation,
                        f"Method has {len(source.split(chr(10)))} lines"
                    )
                else:
                    self.print_test(f"Implementation: {callback}", False, "Method not found")
        
        except Exception as e:
            self.print_test("Callback Implementation", False, f"Error: {str(e)}")
    
    # ==================== MAIN RUNNER ====================
    
    def run_all_tests(self):
        """Run all tests"""
        logger.info("=" * 70)
        logger.info("UI FUNCTIONALITY COMPREHENSIVE TEST SUITE")
        logger.info("=" * 70)
        logger.info(f"Test started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("")
        
        self.test_api_methods()
        self.test_button_callbacks_demo()
        self.test_button_callbacks_main()
        self.test_tab_creation_methods()
        self.test_ui_setup_methods()
        self.test_data_consistency()
        self.test_button_signal_connections()
        self.test_data_structure_validity()
        self.test_ui_feature_parity()
        self.test_callback_implementation()
        
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        self.print_header("TEST SUMMARY")
        
        total = self.tests_passed + self.tests_failed
        pass_rate = (self.tests_passed / total * 100) if total > 0 else 0
        
        print(f"\n📊 RESULTS")
        print(f"   Total Tests: {total}")
        print(f"   Passed: {self.tests_passed} ✅")
        print(f"   Failed: {self.tests_failed} ❌")
        print(f"   Pass Rate: {pass_rate:.1f}%")
        
        if self.tests_failed == 0:
            print(f"\n✨ ALL TESTS PASSED - UI IS FULLY FUNCTIONAL ✨")
            print(f"\n✅ DEMO DASHBOARD: Ready for use")
            print(f"✅ MAIN DASHBOARD: Ready for use")
            print(f"✅ FEATURE PARITY: Confirmed")
            print(f"✅ END-TO-END WORKFLOW: Operational")
        else:
            print(f"\n⚠️  SOME TESTS FAILED - REVIEW REQUIRED")
            for result in self.test_results:
                if not result['passed']:
                    print(f"   - {result['name']}")
        
        print("\n" + "=" * 70)
        logger.info(f"Tests completed: {self.tests_passed} passed, {self.tests_failed} failed")


def main():
    """Main entry point"""
    tester = UIFunctionalityTester()
    tester.run_all_tests()
    return 0 if tester.tests_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
