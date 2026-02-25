#!/usr/bin/env python3
"""
Mental Health Support Chatbot - Application Entry Point
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import create_app
from backend.config import Config


def main():
    """Start the application"""
    print("=" * 60)
    print("  MindCare - Mental Health Support Chatbot")
    print("=" * 60)
    print()
    
    app, socketio = create_app()
    
    print(f"  Server starting on http://localhost:{Config.PORT}")
    print(f"  WebSocket enabled for real-time chat")
    print(f"  Session-based conversation tracking")
    print()
    print("  WARNING: This is a support tool, not a replacement for")
    print("  professional mental health services.")
    print()
    print("  Crisis? Call 988 (Suicide & Crisis Lifeline)")
    print("=" * 60)
    print()
    
    socketio.run(
        app,
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG,
        allow_unsafe_werkzeug=True
    )


if __name__ == '__main__':
    main()