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

    try:
        from flask_app import app, HOST, PORT, DEBUG, DEMO_MODE

        print(f"🌐 The app will be available at: http://localhost:{PORT}")
        print(
            f"🔒 Demo Mode: {'ON (sensitive data masked)' if DEMO_MODE else 'OFF (full data shown)'}"
        )
        print("🛑 Press Ctrl+C to stop the server")
        print("-" * 50)

        app.run(host=HOST, port=PORT, debug=DEBUG)
    except KeyboardInterrupt:
        print("\n👋 Shutting down the server...")
    except Exception as e:
        print(f"❌ Error starting the app: {e}")
        print(
            "💡 Make sure you have installed all requirements: pip install flask pandas"
        )
