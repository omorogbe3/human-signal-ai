#!/usr/bin/env python3
"""
Simple run script for Human-Signal AI
Usage: python run.py
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == "__main__":
    try:
        from main import main
        print("🚀 Starting Human-Signal AI...")
        print("📱 Dashboard will be available at: http://localhost:8000")
        print("⏹️  Press Ctrl+C to stop the system")
        print("-" * 50)
        main()
    except KeyboardInterrupt:
        print("\n🛑 Human-Signal AI stopped by user")
    except Exception as e:
        print(f"❌ Error starting Human-Signal AI: {e}")
        sys.exit(1)
