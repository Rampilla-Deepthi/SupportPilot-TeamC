import unittest
from app import create_app

class AuthTests(unittest.TestCase):
    def test_signup_login_logout(self):
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://",
                          "ADMIN_EMAIL": None})
        c = app.test_client()
        user = {"name": "Demo User", "email": "demo@example.com",
                "password": "DemoPass123", "confirm": "DemoPass123"}
        self.assertEqual(c.get("/overview").status_code, 302)
        self.assertEqual(c.post("/api/auth/register", json={}).status_code, 400)
        self.assertEqual(c.post("/api/auth/register", json=user).status_code, 201)
        self.assertEqual(c.get("/overview").status_code, 200)
        self.assertEqual(c.post("/api/auth/register", json=user).status_code, 409)
        self.assertEqual(c.post("/api/auth/logout").status_code, 401)  # no CSRF header
        csrf = c.get_cookie("csrf_access_token").value
        self.assertEqual(c.post("/api/auth/logout", headers={"X-CSRF-TOKEN": csrf}).status_code, 200)
        self.assertEqual(c.get("/overview").status_code, 302)
        self.assertEqual(c.post("/api/auth/login", json=user).status_code, 200)

if __name__ == "__main__":
    unittest.main()
