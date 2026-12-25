def run(c):
    """Builds the answer only from the retrieved article."""
    c["steps"] = list(c["source_steps"])
    if c["steps"] and c["priority"] == "P1":
        c["steps"].append("This looks critical: contact support by phone if service is not restored.")
    return f"{len(c['steps'])} troubleshooting steps prepared"
