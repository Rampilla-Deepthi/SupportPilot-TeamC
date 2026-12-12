
import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

# Load prepared datasets
train_original = pd.read_csv("data/train_original.csv")
train_augmented = pd.read_csv("data/train_augmented.csv")
test_data = pd.read_csv("data/test_original.csv")

X_test = test_data["text"]
y_test = test_data["category"]


def train_and_evaluate(train_data, model_name, save_path):
    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True
        )),
        ("classifier", LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42
        ))
    ])

    model.fit(train_data["text"], train_data["category"])

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(y_test, predictions, average="macro")

    print(f"\n========== {model_name} ==========")
    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Macro F1-score: {macro_f1:.4f}")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=model.classes_
    ))

    joblib.dump(model, save_path)
    print(f"\nModel saved to: {save_path}")

    return accuracy, macro_f1


# Train baseline model
baseline_accuracy, baseline_f1 = train_and_evaluate(
    train_original,
    "BASELINE MODEL",
    "models/telecom_classifier_baseline.pkl"
)

# Train augmented model
augmented_accuracy, augmented_f1 = train_and_evaluate(
    train_augmented,
    "AUGMENTED MODEL",
    "models/telecom_classifier_augmented.pkl"
)

# Final comparison
print("\n========== MODEL COMPARISON ==========")
print(f"Baseline Accuracy:  {baseline_accuracy * 100:.2f}%")
print(f"Augmented Accuracy: {augmented_accuracy * 100:.2f}%")
print(f"Baseline Macro F1:  {baseline_f1:.4f}")
print(f"Augmented Macro F1: {augmented_f1:.4f}")

print("\nAccuracy Change:",
      f"{(augmented_accuracy - baseline_accuracy) * 100:+.2f} percentage points")

print("Macro F1 Change:",
      f"{augmented_f1 - baseline_f1:+.4f}")
