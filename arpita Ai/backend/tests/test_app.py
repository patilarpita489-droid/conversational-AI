"""
Integration tests for Flask application factory, health routes, and error handlers.
"""

import unittest
from app import create_app


class TestApp(unittest.TestCase):
    """Test Flask App creation, routes, and responses."""

    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()

    def test_app_created(self):
        self.assertIsNotNone(self.app)
        self.assertTrue(self.app.config["TESTING"])
        self.assertEqual(self.app.config["GEMINI_MODEL"], "gemini-3.5-flash")

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "online")
        self.assertIn("gemini", data)
        self.assertIn("primary_model", data["gemini"])

    def test_models_endpoint(self):
        response = self.client.get("/api/models")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("primary_model", data)
        self.assertIn("fallback_models", data)

    def test_404_not_found(self):
        response = self.client.get("/api/non-existent-endpoint")
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertIn("error", data)

    def test_405_method_not_allowed(self):
        response = self.client.get("/api/chat")  # /api/chat expects POST
        self.assertEqual(response.status_code, 405)
        data = response.get_json()
        self.assertIn("error", data)

    def test_cors_options_preflight(self):
        response = self.client.options(
            "/api/chat",
            headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "POST"}
        )
        self.assertIn(response.status_code, (200, 204))
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "*")

    def test_root_route_serves_frontend(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
