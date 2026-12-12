import pandas as pd

df = pd.read_csv("data/telecom_ml_dataset.csv")

print("========== ML DATASET SUMMARY ==========")
print("Total records:", len(df))
print("Total categories:", df["category"].nunique())

print("\n========== CATEGORY DISTRIBUTION ==========")
print(df["category"].value_counts())

print("\n========== CATEGORY PERCENTAGES ==========")
print(
    df["category"].value_counts(normalize=True).mul(100).round(2)
)

print("\n========== MINIMUM CLASS SIZE ==========")
print("Smallest category:",
      df["category"].value_counts().min())

print("\n========== MAXIMUM CLASS SIZE ==========")
print("Largest category:",
      df["category"].value_counts().max())