#!/usr/bin/env python3
"""
Script to toggle demo mode for the HR Resume Filter app.
"""

import os
import sys


def toggle_demo_mode():
    """Toggle demo mode on/off"""
    current_mode = os.getenv("DEMO_MODE", "true").lower() in ("true", "1", "yes", "on")
    new_mode = not current_mode

    print(
        f"Current Demo Mode: {'🔒 ON (sensitive data masked)' if current_mode else '🔓 OFF (full data shown)'}"
    )
    print(
        f"New Demo Mode: {'🔒 ON (sensitive data masked)' if new_mode else '🔓 OFF (full data shown)'}"
    )

    # Set environment variable for current session
    os.environ["DEMO_MODE"] = str(new_mode).lower()

    print("\nTo make this permanent, you can:")
    print("1. Set environment variable: export DEMO_MODE=false")
    print("2. Edit config.py file")
    print("3. Use the toggle in the web interface")

    return new_mode


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "on":
            os.environ["DEMO_MODE"] = "true"
            print("🔒 Demo Mode: ON (sensitive data masked)")
        elif sys.argv[1] == "off":
            os.environ["DEMO_MODE"] = "false"
            print("🔓 Demo Mode: OFF (full data shown)")
        else:
            print("Usage: python toggle_demo_mode.py [on|off]")
    else:
        toggle_demo_mode()
