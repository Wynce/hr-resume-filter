#!/usr/bin/env python3
"""
Simple launcher script for the Gradio HR Resume Filter app.
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gradio_app import create_gradio_interface

if __name__ == "__main__":
    print("🚀 Starting HR Resume Filter Gradio App...")
    print("📊 Make sure your resumes.db file exists in the current directory")
    print("🌐 The app will be available at: http://localhost:7860")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)

    try:
        interface = create_gradio_interface()
        interface.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            show_error=True,
            inbrowser=True,  # Automatically open browser
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down the server...")
    except Exception as e:
        print(f"❌ Error starting the app: {e}")
        print(
            "💡 Make sure you have installed all requirements: pip install -r requirements.txt"
        )
