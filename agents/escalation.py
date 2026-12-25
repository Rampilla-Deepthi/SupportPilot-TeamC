from .validation import THRESHOLD

def run(c):
    c["escalate"] = c["confidence"] < THRESHOLD
    return "Escalated for human review" if c["escalate"] else "No escalation needed"
