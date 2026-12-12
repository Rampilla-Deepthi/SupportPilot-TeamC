
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Load both models
baseline_model = joblib.load(
    "models/telecom_classifier_baseline.pkl"
)

augmented_model = joblib.load(
    "models/telecom_classifier_augmented.pkl"
)

# Manually labelled evaluation examples
examples = [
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
     "Network Connectivity")
]

df = pd.DataFrame(examples, columns=["text", "expected_category"])

X = df["text"]
y = df["expected_category"]

# Generate predictions
baseline_predictions = baseline_model.predict(X)
augmented_predictions = augmented_model.predict(X)

# Calculate accuracy
baseline_accuracy = accuracy_score(y, baseline_predictions)
augmented_accuracy = accuracy_score(y, augmented_predictions)

print("\n========== MANUAL EVALUATION ==========")

print(f"\nBaseline Accuracy: {baseline_accuracy * 100:.2f}%")
print(f"Augmented Accuracy: {augmented_accuracy * 100:.2f}%")

print("\n========== BASELINE CLASSIFICATION REPORT ==========")
print(classification_report(
    y,
    baseline_predictions,
    zero_division=0
))

print("\n========== AUGMENTED CLASSIFICATION REPORT ==========")
print(classification_report(
    y,
    augmented_predictions,
    zero_division=0
))

# Complaint-by-complaint comparison
df["baseline_prediction"] = baseline_predictions
df["augmented_prediction"] = augmented_predictions

df["baseline_correct"] = (
    df["baseline_prediction"] == df["expected_category"]
)

df["augmented_correct"] = (
    df["augmented_prediction"] == df["expected_category"]
)

print("\n========== DETAILED RESULTS ==========")

for _, row in df.iterrows():
    print("\nComplaint:", row["text"])
    print("Expected:", row["expected_category"])
    print("Baseline:", row["baseline_prediction"],
          "| Correct:", row["baseline_correct"])
    print("Augmented:", row["augmented_prediction"],
          "| Correct:", row["augmented_correct"])

# Save results
df.to_csv("data/manual_evaluation_results.csv", index=False)

print("\n========== FINAL COMPARISON ==========")
print("Baseline correct:",
      df["baseline_correct"].sum(), "/ 15")

print("Augmented correct:",
      df["augmented_correct"].sum(), "/ 15")

print("\nResults saved to data/manual_evaluation_results.csv")
