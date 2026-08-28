"""
Server Launcher Script for Zeno AI Assistant.
Usage:
    python backend/run.py
"""

import os
import sys
from pathlib import Path

# Ensure backend directory is in sys.path
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app

app = create_app(os.getenv("FLASK_ENV", "development"))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development").lower() == "development"
    primary_model = app.config.get("GEMINI_MODEL", "gemini-3.5-flash")
    
    print("\n" + "=" * 65)
    print(" 🚀 ZENO AI ASSISTANT - SERVER LAUNCHER (v2.0)")
    print("=" * 65)
    print(f" • Server URL:      http://127.0.0.1:{port}")
    print(f" • Chat API:        http://127.0.0.1:{port}/api/chat")
    print(f" • Health Check:    http://127.0.0.1:{port}/api/health")
    print(f" • Primary Model:   {primary_model}")
    print("=" * 65 + "\n")
    
    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug
    )
