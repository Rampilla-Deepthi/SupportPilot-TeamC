import unittest
from app import create_app

class TicketTests(unittest.TestCase):
    def test_create_and_isolate(self):
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://", "ADMIN_EMAIL": None})
        def signup(email):
            c = app.test_client()
            c.post("/api/auth/register", json={"name": "Demo User", "email": email,
                   "password": "DemoPass123", "confirm": "DemoPass123"})
            return c, {"X-CSRF-TOKEN": c.get_cookie("csrf_access_token").value}
        a, head = signup("a@example.com")
        ticket = {"customer_name": "Demo User", "email": "a@example.com", "phone": "9000000000",
                  "subject": "No network", "category": "Network Connectivity",
                  "description": "My mobile network is not working."}
        self.assertEqual(a.post("/api/tickets", json={}, headers=head).status_code, 400)
        self.assertEqual(a.post("/api/tickets", json=ticket, headers=head).status_code, 201)
        for url in ("/overview", "/tickets", "/tickets/new", "/tickets/1", "/dashboard", "/sla"):
            self.assertEqual(a.get(url).status_code, 200, url)
        self.assertEqual(a.get("/analytics").status_code, 403)
        b, _ = signup("b@example.com")
        self.assertEqual(b.get("/tickets/1").status_code, 404)

if __name__ == "__main__":
    unittest.main()
