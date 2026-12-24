import unittest
from app import create_app
from database.models import Email, Ticket

class EscalationTests(unittest.TestCase):
    def test_escalate_filter_resolve(self):
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://",
                          "ADMIN_EMAIL": "admin@example.com", "ADMIN_PASSWORD": "AdminPass123"})
        c = app.test_client()
        c.post("/api/auth/login", json={"email": "admin@example.com", "password": "AdminPass123"})
        h = {"X-CSRF-TOKEN": c.get_cookie("csrf_access_token").value}
        c.post("/api/tickets", headers=h, json={"customer_name": "Demo User", "email": "d@example.com",
               "phone": "9000000000", "subject": "Please help", "category": "Call Drops",
               "description": "Something is wrong please help me"})
        with app.app_context():
            self.assertEqual(Ticket.query.one().jira_id, "DEMO-1")
            self.assertEqual(Email.query.one().status, "Simulated")
        for query in ("", "?q=TKT-00001", "?status=Escalated&sort=confidence&dir=asc", "?q=%25"):
            self.assertEqual(c.get("/tickets" + query).status_code, 200)
        self.assertEqual(c.post("/api/tickets/1/status", headers=h, json={"status": "Resolved"}).status_code, 200)
        self.assertIn(b"Simulated", c.get("/tickets/1").data)

if __name__ == "__main__":
    unittest.main()
