
import pandas as pd
from sklearn.model_selection import train_test_split

# Load original Comcast dataset
original = pd.read_csv("data/telecom_ml_dataset.csv")

# Load supplementary examples
supplementary = pd.read_csv(
    "data/telecom_supplementary_examples.csv"
)

# Check required columns
assert list(original.columns) == ["text", "category"]
assert {"text", "category", "source"}.issubset(supplementary.columns)

# Split ONLY the original dataset
X_train, X_test, y_train, y_test = train_test_split(
    original["text"],
    original["category"],
    test_size=0.20,
    random_state=42,
    stratify=original["category"]
)

# Create original training dataset
train_original = pd.DataFrame({
    "text": X_train,
    "category": y_train
})

# Keep the original test dataset untouched
test_original = pd.DataFrame({
    "text": X_test,
    "category": y_test
})

# Add supplementary examples only to training data
supplementary = supplementary[["text", "category"]]

train_augmented = pd.concat(
    [train_original, supplementary],
    ignore_index=True
)

# Save all three datasets
train_original.to_csv("data/train_original.csv", index=False)
train_augmented.to_csv("data/train_augmented.csv", index=False)
test_original.to_csv("data/test_original.csv", index=False)

print("========== DATA PREPARATION COMPLETE ==========")
print("Original training examples:", len(train_original))
print("Supplementary examples:", len(supplementary))
print("Augmented training examples:", len(train_augmented))
print("Testing examples:", len(test_original))

print("\nAugmented category distribution:")
print(train_augmented["category"].value_counts())
