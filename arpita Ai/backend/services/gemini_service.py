"""
Legacy proxy module to app.services.gemini_service for backward compatibility.
"""

from app.services.gemini_service import GeminiService, gemini_service

__all__ = ["GeminiService", "gemini_service"]
