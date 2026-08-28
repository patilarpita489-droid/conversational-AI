"""
Health Check and Diagnostics Blueprint.
Provides GET /api/health, GET /api/models, and GET /api/debug endpoints.
"""

import os
from flask import Blueprint, jsonify
from ..services.gemini_service import gemini_service
from ..utils.logger import get_logger

logger = get_logger("health_routes")
health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint returning system status and Gemini service diagnostics.
    """
    status_info = gemini_service.get_status()
    return jsonify({
        "status": "online",
        "service": "Zeno AI Assistant Backend",
        "version": "2.0.0",
        "gemini": status_info
    }), 200


@health_bp.route("/models", methods=["GET"])
def list_models():
    """
    Returns the configured primary model and list of active fallback models.
    """
    return jsonify({
        "primary_model": gemini_service.primary_model,
        "fallback_models": gemini_service.fallback_models,
        "active_sdk": gemini_service._sdk_type or "None"
    }), 200


@health_bp.route("/debug", methods=["GET"])
def debug_env():
    """
    Real-time diagnostic endpoint — shows environment variable loading status.
    Useful for debugging API key and model configuration issues.
    """
    raw_key = os.getenv("GEMINI_API_KEY", "")
    key_loaded = bool(raw_key)
    key_preview = (raw_key[:8] + "..." + raw_key[-4:]) if len(raw_key) > 12 else ("SET" if key_loaded else "NOT SET")

    return jsonify({
        "env_loaded": key_loaded,
        "api_key_preview": key_preview,
        "api_key_length": len(raw_key),
        "gemini_model": os.getenv("GEMINI_MODEL", "NOT SET"),
        "flask_env": os.getenv("FLASK_ENV", "NOT SET"),
        "service_api_key_set": bool(gemini_service.api_key),
        "service_primary_model": gemini_service.primary_model,
        "service_sdk": gemini_service._sdk_type or "None",
        "service_configured": gemini_service.get_status().get("configured", False)
    }), 200
