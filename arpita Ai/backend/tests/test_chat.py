"""
Tests for /api/chat endpoint validation and error handling.
"""

import unittest
from app import create_app


class TestChatRoutes(unittest.TestCase):
    """Test /api/chat endpoint."""

    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()

    def test_chat_non_json_content_type(self):
        response = self.client.post(
            "/api/chat",
            data="plain text",
            content_type="text/plain"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_chat_empty_body(self):
        response = self.client.post(
            "/api/chat",
            json={},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_chat_missing_message_field(self):
        response = self.client.post(
            "/api/chat",
            json={"history": []},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_chat_empty_message_string(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "   "},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_chat_invalid_history_format(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "Hello", "history": "not a list"},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_chat_oversized_message(self):
        huge_message = "A" * 15000
        response = self.client.post(
            "/api/chat",
            json={"message": huge_message},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)
        self.assertIn("maximum allowed limit", data["error"])

    def test_chat_non_string_message(self):
        response = self.client.post(
            "/api/chat",
            json={"message": 12345},
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
