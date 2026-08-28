"""
Configuration management for Zeno AI Assistant Backend.
Defines environment-specific settings, Gemini model parameters, and token limits.

IMPORTANT: All os.getenv() calls are inside __init__ so they are evaluated
at INSTANCE creation time (not at class definition time). This ensures that
load_dotenv() in app/__init__.py always runs before any config values are read.
"""

import os
from pathlib import Path
from typing import List


# Paths — these are safe to compute at module level (no env dependency)
BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"


class Config:
    """Base configuration. All env reads happen in __init__ to avoid timing issues."""

    LOG_LEVEL = "INFO"
    DEBUG = False
    TESTING = False

    def __init__(self):
        self.SECRET_KEY = os.getenv("SECRET_KEY", "zeno-ai-secure-secret-key-2026")

        # Gemini API Configuration — read dynamically so load_dotenv() is respected
        self.GEMINI_API_KEY = (
            os.getenv("GEMINI_API_KEY", "")
            .strip()
            .strip("\"'")
            .strip()
        )
        self.GEMINI_MODEL = (
            os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
            .strip()
            .strip("\"'")
            .strip()
        ) or "gemini-3.5-flash"

        # Fallback model chain
        _fallback_raw = os.getenv(
            "GEMINI_FALLBACK_MODELS",
            "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash,gemini-1.5-pro"
        )
        self.FALLBACK_MODELS: List[str] = [
            m.strip().strip("\"'").strip()
            for m in _fallback_raw.split(",")
            if m.strip()
        ]

        # Model Generation Parameters
        self.MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "8192"))
        self.TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
        self.TOP_P = float(os.getenv("TOP_P", "0.95"))
        self.TOP_K = int(os.getenv("TOP_K", "40"))

        # NLP & Context Window
        self.MAX_CONTEXT_MESSAGES = int(os.getenv("MAX_CONTEXT_MESSAGES", "12"))
        self.MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", "10000"))

        # Static Directory
        self.FRONTEND_FOLDER = FRONTEND_DIR

        # CORS Configuration
        self.CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")


class DevelopmentConfig(Config):
    """Development environment configuration."""
    LOG_LEVEL = "DEBUG"
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production environment configuration."""
    LOG_LEVEL = "INFO"
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing environment configuration — uses a dummy API key."""
    LOG_LEVEL = "WARNING"
    DEBUG = True
    TESTING = True

    def __init__(self):
        super().__init__()
        # Override with test key so tests don't require a real key
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "test_gemini_api_key_12345")


# Configuration dictionary for easy lookup
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(config_name: str = None) -> Config:
    """
    Returns an INSTANCE of the appropriate Config class.
    Instantiating here (not returning the class) ensures os.getenv()
    is called AFTER load_dotenv() has run.
    """
    if not config_name:
        config_name = os.getenv("FLASK_ENV", "development").lower()
    config_class = config_by_name.get(config_name, DevelopmentConfig)
    return config_class()   # <-- INSTANCE, not the class

