"""
Routes package for Zeno AI backend.
"""

from .chat_routes import chat_bp
from .health_routes import health_bp
from .static_routes import static_bp

__all__ = [
    "chat_bp",
    "health_bp",
    "static_bp"
]
