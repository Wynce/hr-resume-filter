#!/usr/bin/env python3
"""
Simple launcher script for the Flask HR Resume Filter app.
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting HR Resume Filter Flask App...")
    print("📊 Make sure your resumes.db file exists in the current directory")
    print("🌐 The app will be available at: http://localhost:7860")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        from flask_app import app

        app.run(host="0.0.0.0", port=7860, debug=False)
    except KeyboardInterrupt:
        print("\n👋 Shutting down the server...")
    except Exception as e:
        print(f"❌ Error starting the app: {e}")
        print(
            "💡 Make sure you have installed all requirements: pip install flask pandas"
        )
