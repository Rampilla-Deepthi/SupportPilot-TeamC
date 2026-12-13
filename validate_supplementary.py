from pathlib import Path
import pandas as pd

DEFAULT_FILE_PATH = Path("data/telecom_supplementary_examples.csv")
REQUIRED_COLUMNS = {"text", "category", "source"}


def validate_supplementary_dataset(file_path: Path = DEFAULT_FILE_PATH) -> pd.DataFrame:
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Supplementary dataset not found at: {file_path.resolve()}")

    df = pd.read_csv(file_path)
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        raise KeyError(
            f"Missing required columns: {sorted(missing_cols)}. Available columns: {df.columns.tolist()}"
        )

    print("========== SUPPLEMENTARY DATASET VALIDATION ==========")
    print(f"\nDataset Shape: {df.shape}")

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nMissing Values:")
    print(df.isnull().sum().to_string())

    print("\nCategory Distribution:")
    print(df["category"].fillna("<MISSING>").value_counts().to_string())

    print("\nSource Distribution:")
    print(df["source"].fillna("<MISSING>").value_counts().to_string())

    non_null_text = df["text"].dropna().astype(str).str.strip()
    duplicate_texts = int(non_null_text.duplicated().sum())
    empty_texts = int(non_null_text.eq("").sum())

    print("\nDuplicate Complaint Texts:")
    print(duplicate_texts)

    print("\nEmpty Complaint Texts:")
    print(empty_texts)

    print("\nAll Examples:")
    for idx, row in enumerate(df.itertuples(index=False), start=1):
        category_val = getattr(row, "category", "<MISSING>")
        text_val = getattr(row, "text", "<MISSING>")
        print(f"{idx}. [{category_val}] {text_val}")

    print("\nValidation completed!")
    return df


if __name__ == "__main__":
    validate_supplementary_dataset()