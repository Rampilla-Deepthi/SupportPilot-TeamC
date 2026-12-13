from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.pipeline import Pipeline

TRAIN_ORIG_PATH = Path("data/train_original.csv")
TRAIN_AUG_PATH = Path("data/train_augmented.csv")
TEST_PATH = Path("data/test_original.csv")

BASELINE_MODEL_PATH = Path("models/telecom_classifier_baseline.pkl")
AUGMENTED_MODEL_PATH = Path("models/telecom_classifier_augmented.pkl")


def load_and_clean_split(csv_path: Path, split_name: str) -> tuple[pd.Series, pd.Series]:
    if not csv_path.exists():
        raise FileNotFoundError(f"{split_name} file not found at: {csv_path.resolve()}")

    df = pd.read_csv(csv_path)
    required_cols = {"text", "category"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise KeyError(f"{split_name} missing required columns: {sorted(missing_cols)}")

    cleaned = df.dropna(subset=["text", "category"]).copy()
    cleaned["text"] = cleaned["text"].astype(str).str.strip()
    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned = cleaned[(cleaned["text"] != "") & (cleaned["category"] != "")]

    if cleaned.empty:
        raise ValueError(f"{split_name} has no valid rows after cleaning.")

    return cleaned["text"], cleaned["category"]


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True,
        )),
        ("classifier", LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42,
        )),
    ])


def train_and_evaluate(
    X_train: pd.Series,
    y_train: pd.Series,
    X_test: pd.Series,
    y_test: pd.Series,
    model_name: str,
    save_path: Path,
) -> tuple[float, float]:
    model = build_pipeline()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = float(accuracy_score(y_test, predictions))
    macro_f1 = float(f1_score(y_test, predictions, average="macro", zero_division=0))
    labels = sorted(y_test.unique())

    print(f"\n========== {model_name} ==========")
    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Macro F1-score: {macro_f1:.4f}")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=labels,
        zero_division=0,
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=labels,
    ))

    save_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, save_path)
    print(f"\nModel saved to: {save_path.resolve()}")

    return accuracy, macro_f1


def main() -> None:
    X_train_orig, y_train_orig = load_and_clean_split(TRAIN_ORIG_PATH, "train_original")
    X_train_aug, y_train_aug = load_and_clean_split(TRAIN_AUG_PATH, "train_augmented")
    X_test, y_test = load_and_clean_split(TEST_PATH, "test_original")

    baseline_accuracy, baseline_f1 = train_and_evaluate(
        X_train_orig,
        y_train_orig,
        X_test,
        y_test,
        "BASELINE MODEL",
        BASELINE_MODEL_PATH,
    )

    augmented_accuracy, augmented_f1 = train_and_evaluate(
        X_train_aug,
        y_train_aug,
        X_test,
        y_test,
        "AUGMENTED MODEL",
        AUGMENTED_MODEL_PATH,
    )

    print("\n========== MODEL COMPARISON ==========")
    print(f"Baseline Accuracy:  {baseline_accuracy * 100:.2f}%")
    print(f"Augmented Accuracy: {augmented_accuracy * 100:.2f}%")
    print(f"Baseline Macro F1:  {baseline_f1:.4f}")
    print(f"Augmented Macro F1: {augmented_f1:.4f}")

    print(
        "\nAccuracy Change:",
        f"{(augmented_accuracy - baseline_accuracy) * 100:+.2f} percentage points",
    )
    print(f"Macro F1 Change: {augmented_f1 - baseline_f1:+.4f}")


if __name__ == "__main__":
    main()