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
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

DATA_PATH = Path("data/telecom_ml_dataset.csv")
MODEL_PATH = Path("models/telecom_classifier.pkl")


def load_dataset(csv_path: Path = DATA_PATH) -> tuple[pd.Series, pd.Series]:
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {csv_path.resolve()}")

    df = pd.read_csv(csv_path)
    required_cols = {"text", "category"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise KeyError(f"Missing required columns: {sorted(missing_cols)}")

    cleaned = df.dropna(subset=["text", "category"]).copy()
    cleaned["text"] = cleaned["text"].astype(str).str.strip()
    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned = cleaned[(cleaned["text"] != "") & (cleaned["category"] != "")]

    if cleaned.empty:
        raise ValueError("No valid rows remaining after cleaning missing/blank entries.")

    print(f"Dataset loaded: {len(cleaned)} valid rows (from {len(df)} total rows).")
    return cleaned["text"], cleaned["category"]


def build_pipeline() -> Pipeline:
    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=5000,
                sublinear_tf=True,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ])


def train_and_save_model(
    csv_path: Path = DATA_PATH,
    model_path: Path = MODEL_PATH,
    test_size: float = 0.20,
    random_state: int = 42,
) -> Pipeline:
    X, y = load_dataset(csv_path)

    class_counts = y.value_counts()
    can_stratify = bool((class_counts >= 2).all()) and y.nunique() > 1
    if not can_stratify:
        print("Warning: Stratified split skipped because at least one class has fewer than 2 samples.")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if can_stratify else None,
    )

    print(f"\nTraining records: {len(X_train)}")
    print(f"Testing records : {len(X_test)}")

    model = build_pipeline()
    print("\nTraining Logistic Regression model...")
    model.fit(X_train, y_train)
    print("Model training completed!")

    y_pred = model.predict(X_test)
    accuracy = float(accuracy_score(y_test, y_pred))
    macro_f1 = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    labels = sorted(y_test.unique())

    print("\n========== MODEL EVALUATION ==========")
    print(f"Accuracy      : {accuracy * 100:.2f}%")
    print(f"Macro F1-score: {macro_f1:.4f}")

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, labels=labels, zero_division=0))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred, labels=labels))

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)

    print("\nModel saved successfully!")
    print(f"Location: {model_path.resolve()}")

    return model


if __name__ == "__main__":
    train_and_save_model()