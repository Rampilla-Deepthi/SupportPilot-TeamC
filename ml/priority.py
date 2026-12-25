import re
RULES = [
    ("Critical", "P1", r"emergency|hospital|entire|whole (area|village|office)|everyone|business"),
    ("High", "P2", r"no (network|signal|service)|not working|not (getting )?activat|deducted|since yesterday|\d+ days"),
    ("Low", "P4", r"sometimes|occasionally|slightly|how (do|to)"),
]

def assess(text):
    for severity, priority, pattern in RULES:
        if re.search(pattern, text, re.I):
            return severity, priority
    return "Medium", "P3"
