#!/usr/bin/env python3
"""
Configuration file for HR Resume Filter app.
"""

import os

# Demo mode configuration
# Set to False to show full sensitive information
# Set to True to mask sensitive information (default)
DEMO_MODE = os.getenv('DEMO_MODE', 'true').lower() in ('true', '1', 'yes', 'on')

# Database configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'resumes.db')

# Server configuration
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', '7860'))
DEBUG = os.getenv('DEBUG', 'false').lower() in ('true', '1', 'yes', 'on')

print(f"🔧 Configuration loaded:")
print(f"   Demo Mode: {'🔒 ON (sensitive data masked)' if DEMO_MODE else '🔓 OFF (full data shown)'}")
print(f"   Database: {DATABASE_PATH}")
print(f"   Server: {HOST}:{PORT}")
print(f"   Debug: {DEBUG}")
