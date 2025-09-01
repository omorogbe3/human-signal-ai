#!/usr/bin/env python3
"""
Test script for Human-Signal AI system
Tests core components without requiring camera access
"""

import sys
import os
import asyncio
import time

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def test_config():
    """Test configuration system"""
    print("🔧 Testing Configuration System...")
    try:
        from utils.config import Config
        
        config = Config()
        print("✅ Configuration loaded successfully")
        
        # Test some config values
        system_name = config.get("system.name")
        print(f"   System name: {system_name}")
        
        port = config.get("server.port")
        print(f"   Server port: {port}")
        
        # Test validation
        if config.validate_config():
            print("✅ Configuration validation passed")
        else:
            print("❌ Configuration validation failed")
            
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

async def test_logging():
    """Test logging system"""
    print("\n📝 Testing Logging System...")
    try:
        from utils.logger import setup_logging, get_logger
        
        # Setup logging
        setup_logging(log_level="INFO", console_output=True)
        print("✅ Logging setup successful")
        
        # Test logger
        logger = get_logger("test")
        logger.info("Test info message")
        logger.warning("Test warning message")
        print("✅ Logger test successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Logging test failed: {e}")
        return False

async def test_cognitive_analyzer():
    """Test cognitive state analyzer"""
    print("\n🧠 Testing Cognitive State Analyzer...")
    try:
        from cognitive.state_analyzer import CognitiveStateAnalyzer
        
        analyzer = CognitiveStateAnalyzer()
        await analyzer.initialize()
        print("✅ Cognitive analyzer initialized")
        
        # Test state analysis
        await analyzer.start()
        print("✅ Cognitive analyzer started")
        
        # Wait a moment for analysis
        await asyncio.sleep(2)
        
        # Get current states
        states = analyzer.get_current_states()
        print(f"✅ Current states: {states}")
        
        # Stop analyzer
        await analyzer.stop()
        await analyzer.cleanup()
        print("✅ Cognitive analyzer stopped and cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ Cognitive analyzer test failed: {e}")
        return False

async def test_dashboard():
    """Test dashboard system"""
    print("\n🖥️  Testing Dashboard System...")
    try:
        from ui.dashboard import DashboardManager
        
        dashboard = DashboardManager()
        await dashboard.initialize()
        print("✅ Dashboard initialized")
        
        # Test HTML generation
        html = dashboard.get_dashboard_html()
        if html and len(html) > 1000:
            print("✅ Dashboard HTML generated successfully")
        else:
            print("❌ Dashboard HTML generation failed")
            return False
        
        await dashboard.cleanup()
        print("✅ Dashboard cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ Dashboard test failed: {e}")
        return False

async def test_imports():
    """Test all module imports"""
    print("\n📦 Testing Module Imports...")
    
    modules_to_test = [
        ("OpenCV", "cv2"),
        ("MediaPipe", "mediapipe"),
        ("NumPy", "numpy"),
        ("FastAPI", "fastapi"),
        ("Uvicorn", "uvicorn"),
        ("Plotly", "plotly"),
        ("Pandas", "pandas"),
        ("Matplotlib", "matplotlib")
    ]
    
    all_passed = True
    
    for name, module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ {name} import failed: {e}")
            all_passed = False
    
    return all_passed

async def run_all_tests():
    """Run all system tests"""
    print("🧪 Human-Signal AI System Test Suite")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Logging", test_logging),
        ("Cognitive Analyzer", test_cognitive_analyzer),
        ("Dashboard", test_dashboard)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print("-" * 50)
    print(f"Total: {total}, Passed: {passed}, Failed: {total - passed}")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to run.")
        return True
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        return False

def main():
    """Main test function"""
    try:
        # Run tests
        success = asyncio.run(run_all_tests())
        
        if success:
            print("\n🚀 System is ready! Run 'python run.py' to start Human-Signal AI")
            return 0
        else:
            print("\n❌ System tests failed. Please fix the issues before running.")
            return 1
            
    except KeyboardInterrupt:
        print("\n🛑 Testing interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error during testing: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
