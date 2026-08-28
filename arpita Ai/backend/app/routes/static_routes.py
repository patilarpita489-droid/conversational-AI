"""
Static Asset & Frontend Delivery Blueprint.
Serves frontend HTML, CSS, JavaScript, and asset files when accessed via Flask server.
"""

from pathlib import Path
from flask import Blueprint, send_from_directory, jsonify, current_app
from ..utils.logger import get_logger

logger = get_logger("static_routes")
static_bp = Blueprint("static_routes", __name__)


@static_bp.route("/", methods=["GET"])
def serve_index():
    """
    Serves frontend index.html on root access.
    """
    frontend_dir = current_app.config.get("FRONTEND_FOLDER")
    if frontend_dir and (Path(frontend_dir) / "index.html").exists():
        return send_from_directory(str(frontend_dir), "index.html")
    
    return jsonify({
        "service": "Zeno AI Assistant Backend",
        "status": "online",
        "chat_endpoint": "/api/chat",
        "health_endpoint": "/api/health"
    }), 200


@static_bp.route("/<path:path>", methods=["GET"])
def serve_static_file(path: str):
    """
    Serves static files (style.css, script.js, icons) from frontend folder.
    """
    frontend_dir = current_app.config.get("FRONTEND_FOLDER")
    if frontend_dir and (Path(frontend_dir) / path).exists():
        return send_from_directory(str(frontend_dir), path)
        
    return jsonify({
        "error": f"Resource '{path}' not found.",
        "status_code": 404
    }), 404
