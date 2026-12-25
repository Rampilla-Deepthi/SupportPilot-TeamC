import os
from datetime import datetime, timezone

LIMITS = {p: float(os.getenv(f"SLA_{p}", h)) for p, h in (("P1", 4), ("P2", 8), ("P3", 24), ("P4", 72))}

def utc(value):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value

def evaluate(t, now=None):
    end = utc(t.resolved_at) if t.resolved_at else (now or datetime.now(timezone.utc))
    hours = (end - utc(t.created_at)).total_seconds() / 3600
    limit = LIMITS.get(t.priority, LIMITS["P3"])
    if t.resolved_at:
        state = "Met" if hours <= limit else "Breached"
    else:
        state = "Breached" if hours > limit else "At risk" if hours > 0.75 * limit else "On track"
    return {"hours": hours, "limit": limit, "state": state}
