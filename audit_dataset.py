import pandas as pd

# Load existing cleaned dataset
df = pd.read_csv("data/Comcast_cleaned.csv")

print("========== DATASET OVERVIEW ==========")
print("Total complaints:", len(df))

print("\n========== CATEGORY DISTRIBUTION ==========")
print(df["Category"].value_counts())

print("\n========== RANDOM COMPLAINT SAMPLES ==========")

for category in df["Category"].dropna().unique():

    print(f"\n--- {category} ---")

    samples = df[df["Category"] == category].sample(
        n=min(10, len(df[df["Category"] == category])),
        random_state=42
    )

    for _, row in samples.iterrows():
        print("-", row["Customer Complaint"])

print("\n========== DUPLICATE CHECK ==========")

print(
    "Duplicate complaint texts:",
    df["Customer Complaint"].duplicated().sum()
)

print("\n========== DUPLICATE LABEL CONFLICT CHECK ==========")

duplicate_groups = (
    df.groupby("Customer Complaint")["Category"]
    .agg(["count", "nunique", "unique"])
)

conflicts = duplicate_groups[
    (duplicate_groups["count"] > 1) &
    (duplicate_groups["nunique"] > 1)
]

print("Duplicate texts with different labels:", len(conflicts))

print("\nConflict examples:")

print(conflicts.head(20).to_string())

# Create a separate manual review dataset

review_df = df[
    df["Category"] == "Other / Human Review"
].copy()

review_df["Corrected_Category"] = ""
review_df["Review_Notes"] = ""

review_df.to_csv(
    "data/manual_label_review.csv",
    index=False
)

print("\nManual review file created!")
print("Records to review:", len(review_df))
print("Saved: data/manual_label_review.csv")