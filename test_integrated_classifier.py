
from classifier import classify_complaint

test_complaints = [
    "My internet connection keeps disconnecting.",
    "I was charged twice for my broadband bill.",
    "My monthly data limit has been exhausted.",
    "Customer support is not responding to my complaint.",
    "My internet speed is extremely slow."
]

print("\n========== SUPPORTPILOT CLASSIFIER TEST ==========")

for complaint in test_complaints:

    result = classify_complaint(complaint)

    print("\nComplaint:", complaint)

    if result["success"]:
        print("Category:", result["category"])
        print("Confidence:", str(result["confidence"]) + "%")
        print("Status:", result["status"])
        print(
            "Human Review:",
            result["requires_human_review"]
        )
    else:
        print("Error:", result["error"])
