from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .db import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

CATEGORIES = ["Network Connectivity", "Call Drops", "Slow Internet",
              "Billing and Recharge", "SIM Activation"]

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="New")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    # Filled by the AI workflow (Phase 3 onward)
    predicted_category = db.Column(db.String(50))
    severity = db.Column(db.String(20))
    priority = db.Column(db.String(2))
    diagnosis_confidence = db.Column(db.Float)
    confidence = db.Column(db.Float)
    assigned_agent = db.Column(db.String(50))
    jira_id = db.Column(db.String(50))
    resolved_at = db.Column(db.DateTime)
    is_demo = db.Column(db.Boolean, default=False)

    @property
    def code(self):
        return f"TKT-{self.id:05d}"

class Analysis(db.Model):
    ticket_id = db.Column(db.Integer, db.ForeignKey("ticket.id"), primary_key=True)
    data = db.Column(db.JSON, nullable=False)

class Email(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey("ticket.id"), nullable=False)
    recipient = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Sent, Simulated, Failed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
