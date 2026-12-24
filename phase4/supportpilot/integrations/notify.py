from flask import current_app
from database.db import db
from database.models import Analysis
from . import email_service, jira_client

def notify(t):
    """Jira (if escalated and not yet filed), then the customer email."""
    analysis = db.session.get(Analysis, t.id)
    steps = analysis.data["steps"] if analysis else []
    if t.status == "Escalated" and not t.jira_id:
        try:
            t.jira_id = jira_client.create_issue(t, steps)
            db.session.commit()
        except Exception:
            current_app.logger.exception("Jira issue creation failed")
    email_service.send(t, steps)
