import unittest
from app import create_app
from seed import seed

class PageTests(unittest.TestCase):
    def test_seed_and_pages(self):
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://",
                          "ADMIN_EMAIL": "admin@example.com", "ADMIN_PASSWORD": "AdminPass123"})
        with app.app_context():
            self.assertEqual(seed(), 20)
            self.assertEqual(seed(), 0)
        c = app.test_client()
        c.post("/api/auth/login", json={"email": "admin@example.com", "password": "AdminPass123"})
        for url in ("/overview", "/dashboard", "/tickets", "/analytics", "/escalations", "/sla", "/tickets/1"):
            self.assertEqual(c.get(url).status_code, 200, url)
