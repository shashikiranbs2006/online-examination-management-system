"""Regression tests for authentication, authorization and CSRF protection."""
import os
import re
import tempfile
import unittest

import src.app as oems


class OEMSSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database = oems.DATABASE
        oems.DATABASE = os.path.join(self.temp_dir.name, "test_oems.db")
        oems.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, SECRET_KEY="test-only-secret")
        oems.init_db()
        self.client = oems.app.test_client()

    def tearDown(self):
        oems.DATABASE = self.original_database
        self.temp_dir.cleanup()

    def csrf(self, page="/register"):
        response = self.client.get(page)
        self.assertEqual(response.status_code, 200)
        match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
        self.assertIsNotNone(match, "Page should render a CSRF token")
        return match.group(1).decode()

    def register(self, role="student", email="student@example.com"):
        token = self.csrf()
        return self.client.post("/register", data={
            "csrf_token": token,
            "name": "Test User",
            "email": email,
            "password": "password123",
            "role": role,
        }, follow_redirects=True)

    def login(self, email="student@example.com"):
        token = self.csrf("/login")
        return self.client.post("/login", data={
            "csrf_token": token,
            "email": email,
            "password": "password123",
        }, follow_redirects=True)

    def test_post_without_csrf_token_is_rejected(self):
        response = self.client.post("/register", data={
            "name": "Test User", "email": "student@example.com",
            "password": "password123", "role": "student",
        })
        self.assertEqual(response.status_code, 400)

    def test_registration_and_login_work_with_csrf(self):
        response = self.register()
        self.assertEqual(response.status_code, 200)
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Available exams", response.data)

    def test_duplicate_email_is_rejected(self):
        self.register()
        response = self.register(email="student@example.com")
        self.assertIn(b"already registered", response.data)

    def test_student_cannot_open_examiner_dashboard(self):
        self.register()
        self.login()
        response = self.client.get("/examiner")
        self.assertEqual(response.status_code, 403)

    def test_logout_requires_post_and_csrf(self):
        self.register()
        self.login()
        self.assertEqual(self.client.get("/logout").status_code, 405)
        token = self.csrf("/student")
        response = self.client.post("/logout", data={"csrf_token": token}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Login", response.data)

    def test_security_headers_are_present(self):
        response = self.client.get("/")
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(response.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(response.headers.get("Cache-Control"), "no-store")


if __name__ == "__main__":
    unittest.main()
