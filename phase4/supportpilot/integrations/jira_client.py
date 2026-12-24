import os
import requests
from flask import current_app

def create_issue(t, steps):
    """Returns the issue key; DEMO-n when nothing is really sent. Raises on failure."""
    url = os.getenv("JIRA_URL", "").rstrip("/")
    if current_app.testing or t.is_demo or not url:
        return f"DEMO-{t.id}"
    description = "\n".join([
        f"Customer: {t.customer_name} ({t.email}, {t.phone})",
        f"Complaint: {t.description}",
        f"AI diagnosis: {t.predicted_category} ({t.diagnosis_confidence}%)",
        f"Priority: {t.priority} ({t.severity}). Confidence: {t.confidence}%",
        "Suggested steps:", *[f"# {s}" for s in steps]])
    response = requests.post(
        f"{url}/rest/api/2/issue", timeout=10,
        auth=(os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN")),
        json={"fields": {"project": {"key": os.getenv("JIRA_PROJECT_KEY")},
                         "issuetype": {"name": os.getenv("JIRA_ISSUE_TYPE", "Task")},
                         "summary": f"[{t.priority}] {t.code}: {t.subject}"[:250],
                         "description": description}})
    response.raise_for_status()
    return response.json()["key"]
