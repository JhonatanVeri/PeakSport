"""Smoke tests: the app boots against PostgreSQL and serves its public pages."""
import unittest

from app import app, db


class SmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()
        cls.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_public_pages(self):
        for path in ("/", "/forgot-password", "/reset-password"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)


if __name__ == "__main__":
    unittest.main()
