"""
Unit tests for GeminiService configuration, status, model fallback chains, and error classifications.
"""

import unittest
from unittest.mock import MagicMock, patch
from app.services.gemini_service import GeminiService
from app.config import TestingConfig


class TestGeminiService(unittest.TestCase):
    """Test suite for GeminiService."""

    def setUp(self):
        self.config = TestingConfig()
        self.service = GeminiService(config=self.config)

    def test_gemini_service_initialization(self):
        self.assertIsNotNone(self.service)
        self.assertEqual(self.service.primary_model, "gemini-3.5-flash")
        self.assertIn("gemini-2.5-flash", self.service.fallback_models)
        self.assertIn("gemini-2.0-flash", self.service.fallback_models)
        self.assertIn("gemini-1.5-flash", self.service.fallback_models)

    def test_candidate_models_ordering(self):
        # Default order
        candidates = self.service._get_candidate_models()
        self.assertEqual(candidates[0], "gemini-3.5-flash")
        self.assertEqual(candidates[1], "gemini-2.5-flash")
        self.assertEqual(candidates[2], "gemini-2.0-flash")

        # Preferred model override
        custom_candidates = self.service._get_candidate_models(preferred_model="gemini-1.5-pro")
        self.assertEqual(custom_candidates[0], "gemini-1.5-pro")
        self.assertIn("gemini-3.5-flash", custom_candidates)

    def test_get_status(self):
        status = self.service.get_status()
        self.assertIsInstance(status, dict)
        self.assertIn("configured", status)
        self.assertIn("primary_model", status)
        self.assertIn("fallback_models", status)
        self.assertIn("sdk", status)
        self.assertEqual(status["primary_model"], "gemini-3.5-flash")

    def test_classify_error_messages(self):
        # Invalid API key
        msg, code = self.service._classify_error("API_KEY_INVALID: bad key", "gemini-3.5-flash")
        self.assertEqual(code, 401)
        self.assertIn("Invalid", msg)

        # Permission denied
        msg, code = self.service._classify_error("PERMISSION_DENIED", "gemini-3.5-flash")
        self.assertEqual(code, 403)

        # Quota exceeded
        msg, code = self.service._classify_error("RESOURCE_EXHAUSTED 429", "gemini-3.5-flash")
        self.assertEqual(code, 429)
        self.assertIn("quota exceeded", msg.lower())

        # Model not found
        msg, code = self.service._classify_error("NOT_FOUND: models/gemini-3.5-flash not found", "gemini-3.5-flash")
        self.assertEqual(code, 404)
        self.assertIn("not found", msg.lower())

        # Safety blocked
        msg, code = self.service._classify_error("Safety filter blocked content", "gemini-3.5-flash")
        self.assertEqual(code, 400)
        self.assertIn("safety", msg.lower())

    def test_missing_api_key_handling(self):
        unconfigured_service = GeminiService()
        unconfigured_service.api_key = ""
        unconfigured_service._genai_client = None
        result = unconfigured_service.generate_response(message="Hello")
        self.assertIn("error", result)
        self.assertEqual(result.get("status_code"), 401)


if __name__ == "__main__":
    unittest.main()
