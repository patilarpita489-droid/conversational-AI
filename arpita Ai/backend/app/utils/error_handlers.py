"""
Centralized Error Handlers and Custom Exception Classes for Zeno AI.
"""

from typing import Dict, Any, Tuple
from flask import Flask, jsonify, request
from .logger import get_logger

logger = get_logger("error_handlers")


class AppException(Exception):
    """Base application exception."""
    def __init__(self, message: str, status_code: int = 500, details: Any = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details

    def to_dict(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "error": self.message,
            "status_code": self.status_code
        }
        if self.details:
            payload["details"] = self.details
        return payload


class ValidationError(AppException):
    """Exception for invalid request payload or validation errors."""
    def __init__(self, message: str, details: Any = None):
        super().__init__(message=message, status_code=400, details=details)


class GeminiAPIException(AppException):
    """Exception for Gemini API communication or quota errors."""
    def __init__(self, message: str, status_code: int = 500, details: Any = None):
        super().__init__(message=message, status_code=status_code, details=details)


def register_error_handlers(app: Flask):
    """
    Registers comprehensive HTTP and application error handlers on the Flask app.
    """

    @app.errorhandler(AppException)
    def handle_app_exception(error: AppException) -> Tuple[Any, int]:
        logger.warning(f"AppException [{error.status_code}]: {error.message}")
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(400)
    def handle_bad_request(error) -> Tuple[Any, int]:
        msg = getattr(error, "description", "Bad Request. Please verify your input.")
        return jsonify({
            "error": msg,
            "status_code": 400
        }), 400

    @app.errorhandler(401)
    def handle_unauthorized(error) -> Tuple[Any, int]:
        return jsonify({
            "error": "Unauthorized. Please check your Gemini API key credentials.",
            "status_code": 401
        }), 401

    @app.errorhandler(404)
    def handle_not_found(error) -> Tuple[Any, int]:
        path = request.path if request else "unknown"
        return jsonify({
            "error": f"Endpoint '{path}' was not found on this server.",
            "status_code": 404
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error) -> Tuple[Any, int]:
        method = request.method if request else "unknown"
        return jsonify({
            "error": f"HTTP method '{method}' is not allowed for this route.",
            "status_code": 405
        }), 405

    @app.errorhandler(429)
    def handle_rate_limit(error) -> Tuple[Any, int]:
        return jsonify({
            "error": "Rate limit or Gemini API quota exceeded. Please slow down and try again shortly.",
            "status_code": 429
        }), 429

    @app.errorhandler(500)
    def handle_internal_server_error(error) -> Tuple[Any, int]:
        logger.error(f"Internal server error: {error}", exc_info=True)
        return jsonify({
            "error": "An internal server error occurred while processing your request.",
            "status_code": 500
        }), 500

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error: Exception) -> Tuple[Any, int]:
        logger.error(f"Unhandled exception: {error}", exc_info=True)
        return jsonify({
            "error": "An unexpected error occurred. Please check server logs.",
            "status_code": 500
        }), 500
