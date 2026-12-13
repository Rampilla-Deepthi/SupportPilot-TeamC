from collections import Counter
from severity import analyze_severity

DEFAULT_TEST_COMPLAINTS = [
    "Complete outage across the entire network",
    "My internet connection keeps disconnecting",
    "My broadband speed is extremely slow",
    "I was charged twice for my monthly bill",
    "I want to know about my recharge plan",
]


def run_severity_test(complaints: list[str] = DEFAULT_TEST_COMPLAINTS) -> list[dict]:
    if not complaints:
        raise ValueError("Complaint list is empty.")

    print("\n========== SEVERITY CLASSIFICATION TEST ==========\n")

    results: list[dict] = []
    severity_counts: Counter[str] = Counter()

    for complaint in complaints:
        result = analyze_severity(complaint) or {}
        severity = str(result.get("severity", "Low"))
        priority = str(result.get("priority", "P4"))

        entry = {
            "complaint": complaint,
            "severity": severity,
            "priority": priority,
        }
        results.append(entry)
        severity_counts[severity] += 1

        print(f"Complaint : {complaint}")
        print(f"Severity  : {severity}")
        print(f"Priority  : {priority}")
        print("-" * 55)

    print("\n========== SUMMARY ==========")
    print(f"Total tested: {len(results)}")
    for level in ("Critical", "High", "Medium", "Low"):
        print(f"  {level:<8}: {severity_counts.get(level, 0)}")

    return results


if __name__ == "__main__":
    run_severity_test()