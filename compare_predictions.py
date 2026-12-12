
import joblib
import pandas as pd

# Load both trained models
baseline_model = joblib.load(
    "models/telecom_classifier_baseline.pkl"
)

augmented_model = joblib.load(
    "models/telecom_classifier_augmented.pkl"
)

# Realistic telecom complaint examples
test_complaints = [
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
    "My connection has been down for the past two days."
]

results = []

print("\n========== MODEL PREDICTION COMPARISON ==========")

for complaint in test_complaints:

    # Baseline prediction
    baseline_prediction = baseline_model.predict([complaint])[0]
    baseline_probabilities = baseline_model.predict_proba([complaint])[0]
    baseline_confidence = max(baseline_probabilities) * 100

    # Augmented prediction
    augmented_prediction = augmented_model.predict([complaint])[0]
    augmented_probabilities = augmented_model.predict_proba([complaint])[0]
    augmented_confidence = max(augmented_probabilities) * 100

    results.append({
        "Complaint": complaint,
        "Baseline Category": baseline_prediction,
        "Baseline Confidence": round(baseline_confidence, 2),
        "Augmented Category": augmented_prediction,
        "Augmented Confidence": round(augmented_confidence, 2),
        "Predictions Match": baseline_prediction == augmented_prediction
    })

    print("\nComplaint:", complaint)
    print("Baseline:", baseline_prediction,
          f"({baseline_confidence:.2f}%)")
    print("Augmented:", augmented_prediction,
          f"({augmented_confidence:.2f}%)")
    print("Match:", baseline_prediction == augmented_prediction)

# Save comparison results
results_df = pd.DataFrame(results)
results_df.to_csv(
    "data/model_prediction_comparison.csv",
    index=False
)

print("\n========== SUMMARY ==========")
print("Total complaints:", len(results_df))
print("Matching predictions:",
      results_df["Predictions Match"].sum())
print("Different predictions:",
      (~results_df["Predictions Match"]).sum())

print("\nDetailed results saved to:")
print("data/model_prediction_comparison.csv")
