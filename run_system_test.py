#!/usr/bin/env python
"""
SmartSITE - Comprehensive System Test
Tests all major components for functionality
"""

import sys
sys.path.insert(0, '.')

print("=" * 70)
print("SMARTSITE - COMPREHENSIVE SYSTEM TEST")
print("=" * 70)
print()

tests_passed = 0
tests_failed = 0

# Test 1: Configuration Loading
print("[1/5] Testing Configuration Loading...")
try:
    from src.utils.config_manager import ConfigManager
    config = ConfigManager.load_config("./config/config.yaml")
    print("    ✓ Configuration loaded successfully")
    print(f"    ✓ Model: {config.get('model', {}).get('name', 'N/A')}")
    print(f"    ✓ Device: {config.get('model', {}).get('device', 'N/A')}")
    tests_passed += 1
except Exception as e:
    print(f"    ✗ Configuration loading failed: {e}")
    tests_failed += 1

print()

# Test 2: Logger
print("[2/5] Testing Logger System...")
try:
    from src.utils.logger import Logger
    logger = Logger.get_logger("test")
    logger.info("Logger test message")
    print("    ✓ Logger initialized successfully")
    print("    ✓ Logging system is functional")
    tests_passed += 1
except Exception as e:
    print(f"    ✗ Logger failed: {e}")
    tests_failed += 1

print()

# Test 3: Model Loading
print("[3/5] Testing Model Loader...")
try:
    from src.models.model_loader import ModelLoader
    model = ModelLoader.load_model("yolov8m", use_gpu=False)
    print("    ✓ YOLOv8 model loaded successfully")
    print("    ✓ Model ready for inference")
    tests_passed += 1
except Exception as e:
    print(f"    ✗ Model loading failed: {e}")
    tests_failed += 1

print()

# Test 4: Database
print("[4/5] Testing Database System...")
try:
    from src.database import DatabaseManager
    db = DatabaseManager()
    session_id = db.create_session("TestSession", "test_video.mp4")
    print(f"    ✓ Database initialized successfully")
    print(f"    ✓ Test session created (ID: {session_id})")
    print("    ✓ SQLite database is operational")
    tests_passed += 1
except Exception as e:
    print(f"    ✗ Database test failed: {e}")
    tests_failed += 1

print()

# Test 5: Main Application
print("[5/5] Testing Main Application...")
try:
    from main import SmartSITE
    app = SmartSITE()
    print("    ✓ SmartSITE application initialized")
    print("    ✓ All core components loaded")
    print("    ✓ Application ready for processing")
    tests_passed += 1
except Exception as e:
    print(f"    ✗ Application initialization failed: {e}")
    tests_failed += 1

print()
print("=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"Tests Passed: {tests_passed}/5")
print(f"Tests Failed: {tests_failed}/5")
print()

if tests_failed == 0:
    print("✓ Configuration System: WORKING")
    print("✓ Logging System: WORKING")
    print("✓ AI Model (YOLOv8): WORKING")
    print("✓ Database (SQLite): WORKING")
    print("✓ Main Application: WORKING")
    print()
    print("STATUS: ALL SYSTEMS OPERATIONAL ✅")
    print("=" * 70)
    sys.exit(0)
else:
    print(f"STATUS: {tests_failed} TEST(S) FAILED ⚠️")
    print("=" * 70)
    sys.exit(1)
