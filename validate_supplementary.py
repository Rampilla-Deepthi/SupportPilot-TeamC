
import pandas as pd

file_path = "data/telecom_supplementary_examples.csv"

df = pd.read_csv(file_path)

print("========== SUPPLEMENTARY DATASET VALIDATION ==========")

print("\nDataset Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nCategory Distribution:")
print(df["category"].value_counts())

print("\nSource Distribution:")
print(df["source"].value_counts())

print("\nDuplicate Complaint Texts:")
print(df["text"].duplicated().sum())

print("\nEmpty Complaint Texts:")
print(df["text"].astype(str).str.strip().eq("").sum())

print("\nAll Examples:")
for index, row in df.iterrows():
    print(f"{index + 1}. [{row['category']}] {row['text']}")

print("\nValidation completed!")
