from datetime import datetime, timezone
from database.db import db
from database.models import Analysis
from integrations.notify import notify
from . import diagnosis, retrieval, resolution, validation, escalation

AGENTS = [("Diagnosis Agent", diagnosis), ("Retrieval Agent", retrieval),
          ("Resolution Agent", resolution), ("Validation Agent", validation),
          ("Escalation Agent", escalation)]

def process(t):
    c = {"text": f"{t.subject}. {t.description}", "description": t.description,
         "email": t.email, "phone": t.phone, "selected": t.category}
    log = [{"agent": name, "status": "Completed", "output": agent.run(c)} for name, agent in AGENTS]
    t.predicted_category, t.severity, t.priority = c["category"], c["severity"], c["priority"]
    t.diagnosis_confidence = round(c["diagnosis"] * 100, 1)
    t.confidence = c["confidence"]
    if c["escalate"]:
        t.status, t.assigned_agent = "Escalated", "Escalation Agent"
    else:
        t.status, t.assigned_agent = "Auto-Resolved", "Resolution Agent"
        t.resolved_at = datetime.now(timezone.utc)
    keep = ("article", "steps", "similarity", "completeness", "checks")
    db.session.add(Analysis(ticket_id=t.id, data={**{k: c[k] for k in keep}, "log": log}))
    db.session.commit()
    notify(t)
