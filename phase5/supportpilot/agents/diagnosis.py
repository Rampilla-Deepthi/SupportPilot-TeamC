from ml.classifier import classify
from ml.priority import assess

def run(c):
    c["category"], c["diagnosis"] = classify(c["text"])
    c["severity"], c["priority"] = assess(c["text"])
    return f"{c['category']} ({c['diagnosis']:.0%}), {c['priority']}"
