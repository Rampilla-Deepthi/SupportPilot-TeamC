THRESHOLD = 70.0

def run(c):
    checks = {
        "Enough complaint detail": len(c["description"].split()) >= 8,
        "Contact details present": bool(c["email"] and c["phone"]),
        "Selected category matches prediction": c["selected"] == c["category"],
        "Relevant article found": c["similarity"] >= 0.2,
        "At least three steps": len(c["steps"]) >= 3,
    }
    completeness = sum(checks.values()) / len(checks)
    c["checks"], c["completeness"] = checks, completeness
    c["confidence"] = round(100 * (0.4 * c["diagnosis"] + 0.4 * c["similarity"] + 0.2 * completeness), 1)
    return f"Confidence {c['confidence']}%"
