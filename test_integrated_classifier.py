from classifier import classify_complaint

DEFAULT_TEST_COMPLAINTS = [
    "My internet connection keeps disconnecting.",
    "I was charged twice for my broadband bill.",
    "My monthly data limit has been exhausted.",
    "Customer support is not responding to my complaint.",
    "My internet speed is extremely slow.",
]


def run_classifier_smoke_test(complaints: list[str] = DEFAULT_TEST_COMPLAINTS) -> list[dict]:
    if not complaints:
        raise ValueError("Complaint list is empty.")

    print("\n========== SUPPORTPILOT CLASSIFIER TEST ==========")

    outputs: list[dict] = []
    success_count = 0
    failure_count = 0
    review_required_count = 0

    for complaint in complaints:
        result = classify_complaint(complaint) or {}
        outputs.append(result)

        print(f"\nComplaint: {complaint}")

        if result.get("success"):
            success_count += 1
            requires_review = bool(result.get("requires_human_review", False))
            if requires_review:
                review_required_count += 1

            print(f"  Category     : {result.get('category', 'N/A')}")
            print(f"  Confidence   : {result.get('confidence', 'N/A')}%")
            print(f"  Status       : {result.get('status', 'N/A')}")
            print(f"  Human Review : {requires_review}")
        else:
            failure_count += 1
            print(f"  Error        : {result.get('error', 'Unknown error')}")

    print("\n========== SMOKE TEST SUMMARY ==========")
    print(f"Total tested         : {len(complaints)}")
    print(f"Succeeded            : {success_count}")
    print(f"Failed               : {failure_count}")
    print(f"Human review flagged : {review_required_count}")

    return outputs


if __name__ == "__main__":
    run_classifier_smoke_test()