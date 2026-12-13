from pathlib import Path
import joblib
import pandas as pd

BASELINE_MODEL_PATH = Path("models/telecom_classifier_baseline.pkl")
AUGMENTED_MODEL_PATH = Path("models/telecom_classifier_augmented.pkl")
OUTPUT_CSV_PATH = Path("data/model_prediction_comparison.csv")

TEST_COMPLAINTS = [
    "My broadband stops working randomly and I have to restart my router.",
    "I was charged more than the amount mentioned in my internet plan.",
    "My provider keeps adding extra charges when I use too much data.",
    "I have been waiting for days but customer care has not responded.",
    "The internet connection is unavailable in my area since yesterday.",
    "My broadband speed becomes extremely slow during the evening.",
    "I contacted support multiple times but nobody has resolved my issue.",
    "My monthly data limit is exhausted and I am receiving additional charges.",
    "The router is connected but I cannot access any websites.",
    "I want to know why my latest broadband bill is higher.",
    "The technician did not arrive for the scheduled appointment.",
    "My internet disconnects whenever I attend an online meeting.",
    "The provider has restricted my internet usage after reaching the data limit.",
    "I have not received any response to my service complaint.",
    "My connection has been down for the past two days.",
]


def load_model(model_path: Path):
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found at: {model_path.resolve()}")
    return joblib.load(model_path)


def compare_models(
    complaints: list[str] = TEST_COMPLAINTS,
    baseline_path: Path = BASELINE_MODEL_PATH,
    augmented_path: Path = AUGMENTED_MODEL_PATH,
    output_path: Path = OUTPUT_CSV_PATH,
) -> pd.DataFrame:
    if not complaints:
        raise ValueError("Complaint list is empty.")

    baseline_model = load_model(baseline_path)
    augmented_model = load_model(augmented_path)

    rows = []
    print("\n========== MODEL PREDICTION COMPARISON ==========")

    for complaint in complaints:
        cleaned = complaint.strip()

        base_pred = str(baseline_model.predict([cleaned])[0])
        base_conf = float(baseline_model.predict_proba([cleaned])[0].max() * 100.0)

        aug_pred = str(augmented_model.predict([cleaned])[0])
        aug_conf = float(augmented_model.predict_proba([cleaned])[0].max() * 100.0)

        conf_diff = round(aug_conf - base_conf, 2)
        matches = base_pred == aug_pred

        rows.append({
            "Complaint": cleaned,
            "Baseline Category": base_pred,
            "Baseline Confidence (%)": round(base_conf, 2),
            "Augmented Category": aug_pred,
            "Augmented Confidence (%)": round(aug_conf, 2),
            "Confidence Diff (Aug - Base)": conf_diff,
            "Predictions Match": matches,
        })

        print(f"\nComplaint: {cleaned}")
        print(f"  Baseline : {base_pred} ({base_conf:.2f}%)")
        print(f"  Augmented: {aug_pred} ({aug_conf:.2f}%)")
        print(f"  Diff     : {conf_diff:+.2f}% | Match: {matches}")

    results_df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(output_path, index=False)

    total = len(results_df)
    matching = int(results_df["Predictions Match"].sum())
    different = total - matching
    agreement_pct = (matching / total) * 100.0
    avg_base_conf = float(results_df["Baseline Confidence (%)"].mean())
    avg_aug_conf = float(results_df["Augmented Confidence (%)"].mean())

    print("\n========== SUMMARY ==========")
    print(f"Total complaints      : {total}")
    print(f"Matching predictions  : {matching} ({agreement_pct:.1f}%)")
    print(f"Different predictions : {different}")
    print(f"Avg Baseline Conf.    : {avg_base_conf:.2f}%")
    print(f"Avg Augmented Conf.   : {avg_aug_conf:.2f}%")
    print(f"\nDetailed results saved to: {output_path.resolve()}")

    return results_df


if __name__ == "__main__":
    compare_models()