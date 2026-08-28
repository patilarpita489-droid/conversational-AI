"""
Zeno AI Assistant - Flask Server Entrypoint.
Provides backward compatibility for direct execution via `python backend/app.py`.
"""

import os
import sys
from pathlib import Path

# Ensure backend directory is in sys.path for direct script execution
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app

# Create Flask application instance
app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "development").lower() == "development"
    primary_model = app.config.get("GEMINI_MODEL", "gemini-3.5-flash")

    print("\n" + "=" * 65)
    print(" 🚀 ZENO AI ASSISTANT - FLASK BACKEND SERVER (v2.0)")
    print("=" * 65)
    print(f" • Server URL:      http://127.0.0.1:{port}")
    print(f" • Chat API:        http://127.0.0.1:{port}/api/chat")
    print(f" • Health Check:    http://127.0.0.1:{port}/api/health")
    print(f" • Primary Model:   {primary_model}")
    print(f" • Fallback Models: {app.config.get('FALLBACK_MODELS', [])}")
    print(f" • Frontend Folder: {app.config.get('FRONTEND_FOLDER')}")
    print("=" * 65 + "\n")

    app.run(host="0.0.0.0", port=port, debug=debug)

