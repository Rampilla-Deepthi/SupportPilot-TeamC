import os
import requests
from requests.auth import HTTPBasicAuth

class JiraService:
    def __init__(self):
        self.url = os.getenv("JIRA_URL", "").rstrip("/")
        self.email = os.getenv("JIRA_EMAIL")
        self.api_token = os.getenv("JIRA_API_TOKEN")
        self.project_key = os.getenv("JIRA_PROJECT_KEY")

    @property
    def configured(self):
        return all([self.url, self.email, self.api_token, self.project_key])

    def create_ticket(self, summary, description, priority="High"):
        if not self.configured:
            return {"success": False, "configured": False, "message": "Jira is not configured. Add Jira credentials to .env."}
        payload = {"fields": {
            "project": {"key": self.project_key},
            "summary": summary[:250],
            "description": {"type": "doc", "version": 1, "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": description[:30000]}]}
            ]},
            "issuetype": {"name": os.getenv("JIRA_ISSUE_TYPE", "Task")},
            "priority": {"name": priority}
        }}
        try:
            response = requests.post(
                f"{self.url}/rest/api/3/issue", json=payload,
                auth=HTTPBasicAuth(self.email, self.api_token),
                headers={"Accept": "application/json", "Content-Type": "application/json"},
                timeout=20
            )
            if response.status_code in (200, 201):
                data = response.json()
                return {"success": True, "configured": True, "ticket_id": data.get("key"),
                        "url": f"{self.url}/browse/{data.get('key')}", "message": "Jira ticket created successfully."}
            return {"success": False, "configured": True, "message": f"Jira API error ({response.status_code}): {response.text[:500]}"}
        except requests.RequestException as exc:
            return {"success": False, "configured": True, "message": f"Jira request failed: {exc}"}
