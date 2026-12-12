
from severity import analyze_severity

test_complaints = [
    "Complete outage across the entire network",
    "My internet connection keeps disconnecting",
    "My broadband speed is extremely slow",
    "I was charged twice for my monthly bill",
    "I want to know about my recharge plan"
]

print("\n========== SEVERITY CLASSIFICATION TEST ==========\n")

for complaint in test_complaints:

    result = analyze_severity(complaint)

    print("Complaint:", complaint)
    print("Severity:", result["severity"])
    print("Priority:", result["priority"])
    print("-" * 55)
