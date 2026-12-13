from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report

BASELINE_MODEL_PATH = Path("models/telecom_classifier_baseline.pkl")
AUGMENTED_MODEL_PATH = Path("models/telecom_classifier_augmented.pkl")
OUTPUT_CSV_PATH = Path("data/manual_evaluation_results.csv")

EVALUATION_EXAMPLES = [
    ("My broadband stops working randomly and I have to restart my router.",
     "Network Connectivity"),
    ("I was charged more than the amount mentioned in my internet plan.",
     "Billing & Payments"),
    ("My provider keeps adding extra charges when I use too much data.",
     "Data Caps & Usage"),
    ("I have been waiting for days but customer care has not responded.",
     "Customer Service"),
    ("The internet connection is unavailable in my area since yesterday.",
     "Network Connectivity"),
    ("My broadband speed becomes extremely slow during the evening.",
     "Internet Speed"),
    ("I contacted support multiple times but nobody has resolved my issue.",
     "Customer Service"),
    ("My monthly data limit is exhausted and I am receiving additional charges.",
     "Data Caps & Usage"),
    ("The router is connected but I cannot access any websites.",
     "Network Connectivity"),
    ("I want to know why my latest broadband bill is higher.",
     "Billing & Payments"),
    ("The technician did not arrive for the scheduled appointment.",
     "Customer Service"),
    ("My internet disconnects whenever I attend an online meeting.",
     "Network Connectivity"),
    ("The provider has restricted my internet usage after reaching the data limit.",
     "Data Caps & Usage"),
    ("I have not received any response to my service complaint.",
     "Customer Service"),
    ("My connection has been down for the past two days.",
     "Network Connectivity"),
]


def load_model(model_path: Path):
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found at: {model_path.resolve()}")
    return joblib.load(model_path)


def get_top_confidences(model, texts: pd.Series) -> list[float] | None:
    if not hasattr(model, "predict_proba"):
        return None
    probs = model.predict_proba(texts.tolist())
    return [round(float(row.max() * 100.0), 2) for row in probs]


def evaluate_manual_examples(
    examples: list[tuple[str, str]] = EVALUATION_EXAMPLES,
    baseline_path: Path = BASELINE_MODEL_PATH,
    augmented_path: Path = AUGMENTED_MODEL_PATH,
    output_path: Path = OUTPUT_CSV_PATH,
) -> pd.DataFrame:
    if not examples:
        raise ValueError("Evaluation examples list is empty.")

    baseline_model = load_model(baseline_path)
    augmented_model = load_model(augmented_path)

    df = pd.DataFrame(examples, columns=["text", "expected_category"])
    df["text"] = df["text"].astype(str).str.strip()
    df["expected_category"] = df["expected_category"].astype(str).str.strip()

    X = df["text"]
    y = df["expected_category"]
    labels = sorted(y.unique())

    baseline_predictions = baseline_model.predict(X.tolist())
    augmented_predictions = augmented_model.predict(X.tolist())

    baseline_accuracy = float(accuracy_score(y, baseline_predictions))
    augmented_accuracy = float(accuracy_score(y, augmented_predictions))

    print("\n========== MANUAL EVALUATION ==========")
    print(f"Baseline Accuracy : {baseline_accuracy * 100:.2f}%")
    print(f"Augmented Accuracy: {augmented_accuracy * 100:.2f}%")
    print(f"Accuracy Delta    : {(augmented_accuracy - baseline_accuracy) * 100:+.2f} percentage points")

    print("\n========== BASELINE CLASSIFICATION REPORT ==========")
    print(classification_report(y, baseline_predictions, labels=labels, zero_division=0))

    print("\n========== AUGMENTED CLASSIFICATION REPORT ==========")
    print(classification_report(y, augmented_predictions, labels=labels, zero_division=0))

    df["baseline_prediction"] = baseline_predictions
    df["augmented_prediction"] = augmented_predictions

    base_conf = get_top_confidences(baseline_model, X)
    aug_conf = get_top_confidences(augmented_model, X)
    if base_conf is not None:
        df["baseline_confidence (%)"] = base_conf
    if aug_conf is not None:
        df["augmented_confidence (%)"] = aug_conf

    df["baseline_correct"] = df["baseline_prediction"] == df["expected_category"]
    df["augmented_correct"] = df["augmented_prediction"] == df["expected_category"]

    print("\n========== DETAILED RESULTS ==========")
    for _, row in df.iterrows():
        base_info = f"{row['baseline_prediction']} ({row['baseline_confidence (%)']}%)" if "baseline_confidence (%)" in df.columns else row["baseline_prediction"]
        aug_info = f"{row['augmented_prediction']} ({row['augmented_confidence (%)']}%)" if "augmented_confidence (%)" in df.columns else row["augmented_prediction"]

        print(f"\nComplaint : {row['text']}")
        print(f"Expected  : {row['expected_category']}")
        print(f"Baseline  : {base_info} | Correct: {row['baseline_correct']}")
        print(f"Augmented : {aug_info} | Correct: {row['augmented_correct']}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    total = len(df)
    base_correct_count = int(df["baseline_correct"].sum())
    aug_correct_count = int(df["augmented_correct"].sum())

    print("\n========== FINAL COMPARISON ==========")
    print(f"Baseline correct : {base_correct_count} / {total}")
    print(f"Augmented correct: {aug_correct_count} / {total}")
    print(f"\nResults saved to: {output_path.resolve()}")

    return df


if __name__ == "__main__":
    evaluate_manual_examples()