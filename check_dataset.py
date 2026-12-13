from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/telecom_ml_dataset.csv")
TARGET_COL = "category"


def summarize_dataset(csv_path: Path = DATA_PATH, target_col: str = TARGET_COL) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {csv_path.resolve()}")

    df = pd.read_csv(csv_path)

    if df.empty:
        raise ValueError("Dataset is empty.")
    if target_col not in df.columns:
        raise KeyError(f"Column '{target_col}' not found. Available columns: {list(df.columns)}")

    missing_count = int(df[target_col].isna().sum())
    cleaned_series = df[target_col].dropna().astype(str).str.strip()
    blank_count = int((cleaned_series == "").sum())
    valid_categories = cleaned_series[cleaned_series != ""]

    counts = valid_categories.value_counts()
    percentages = valid_categories.value_counts(normalize=True).mul(100).round(2)

    print("========== ML DATASET SUMMARY ==========")
    print(f"Total records: {len(df)}")
    print(f"Valid category records: {len(valid_categories)}")
    print(f"Missing ({target_col}): {missing_count} | Blank/whitespace: {blank_count}")
    print(f"Total categories: {counts.nunique()}")

    print("\n========== CATEGORY DISTRIBUTION ==========")
    print(counts.to_string())

    print("\n========== CATEGORY PERCENTAGES (%) ==========")
    print(percentages.to_string())

    if not counts.empty:
        smallest = int(counts.min())
        largest = int(counts.max())
        imbalance_ratio = round(largest / smallest, 2) if smallest > 0 else float("inf")

        print("\n========== CLASS BALANCE METRICS ==========")
        print(f"Smallest category count: {smallest}")
        print(f"Largest category count: {largest}")
        print(f"Imbalance ratio (largest / smallest): {imbalance_ratio}x")


if __name__ == "__main__":
    summarize_dataset()