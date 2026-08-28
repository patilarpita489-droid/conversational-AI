"""
Flask Application Factory for Zeno AI Assistant.
"""

import os
from pathlib import Path
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

# Base paths
PACKAGE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = PACKAGE_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

# ── Load environment variables FIRST, before any local imports ───────────────
# override=True ensures .env values always win, even if the variable is
# already set in the process environment (e.g. from a previous stale import).
env_root = PROJECT_ROOT / ".env"
env_backend = BACKEND_DIR / ".env"

if env_root.exists():
    load_dotenv(dotenv_path=env_root, override=True)
elif env_backend.exists():
    load_dotenv(dotenv_path=env_backend, override=True)
else:
    load_dotenv(override=True)

# ── Local imports AFTER load_dotenv so os.getenv() reads the .env values ─────
from .config import get_config, Config
from .utils.logger import setup_logger, get_logger
from .utils.error_handlers import register_error_handlers
from .routes.chat_routes import chat_bp
from .routes.health_routes import health_bp
from .routes.static_routes import static_bp


def create_app(config_name: str = None) -> Flask:
    """
    Creates and configures an instance of the Flask application.

    Args:
        config_name (str, optional): Configuration mode ('development', 'production', 'testing').

    Returns:
        Flask: Initialized Flask application.
    """
    config_obj = get_config(config_name)

    # Initialize Flask app
    app = Flask(
        __name__,
        static_folder=str(config_obj.FRONTEND_FOLDER),
        static_url_path=""
    )

    # Load configuration
    app.config.from_object(config_obj)

    # Setup structured logger
    setup_logger(level=config_obj.LOG_LEVEL)
    logger = get_logger("app_factory")
    logger.info(f"Creating Zeno AI App [Env: {config_name or os.getenv('FLASK_ENV', 'development')}]")

    # Refresh the Gemini service singleton credentials from fresh config.
    # This is critical: the module-level singleton was created at import time
    # (before create_app runs), so we push the freshly-loaded API key into it.
    try:
        from .services.gemini_service import gemini_service
        gemini_service.refresh_credentials(
            api_key=config_obj.GEMINI_API_KEY,
            model=config_obj.GEMINI_MODEL
        )
        logger.info(
            f"Gemini service refreshed | Key set: {bool(config_obj.GEMINI_API_KEY)} | "
            f"Model: {config_obj.GEMINI_MODEL} | SDK: {gemini_service._sdk_type}"
        )
    except Exception as exc:
        logger.warning(f"Could not refresh Gemini service credentials: {exc}")

    # Configure CORS
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": config_obj.CORS_ORIGINS,
                "methods": ["GET", "POST", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"]
            }
        }
    )

    # Register Blueprints
    app.register_blueprint(chat_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(static_bp)

    # Register Error Handlers
    register_error_handlers(app)

    logger.info(
        f"Flask App Initialized | Primary Model: {config_obj.GEMINI_MODEL} | "
        f"API Key Configured: {bool(config_obj.GEMINI_API_KEY)}"
    )
    return app
