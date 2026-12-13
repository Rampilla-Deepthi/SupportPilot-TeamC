from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/telecom_ml_dataset.csv")
DEFAULT_CATEGORIES = [
    "Data Caps & Usage",
    "Customer Service",
    "Network Connectivity",
]


def inspect_category_samples(
    csv_path: Path = DATA_PATH,
    categories: list[str] = DEFAULT_CATEGORIES,
    limit: int = 20,
) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {csv_path.resolve()}")
    if limit < 1:
        raise ValueError("limit must be at least 1.")

    df = pd.read_csv(csv_path)
    required_cols = {"text", "category"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise KeyError(f"Missing required columns: {sorted(missing_cols)}")

    cleaned = df.dropna(subset=["text", "category"]).copy()
    cleaned["text"] = cleaned["text"].astype(str).str.strip()
    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned = cleaned[cleaned["text"] != ""]

    for category in categories:
        print("\n" + "=" * 55)
        print(f"CATEGORY: {category}")
        print("=" * 55)

        examples = cleaned.loc[cleaned["category"] == category, "text"]
        print(f"Total examples: {len(examples)}")

        if examples.empty:
            print("No complaints found for this category.")
            continue

        for i, complaint in enumerate(examples.head(limit), start=1):
            print(f"{i}. {complaint}")


if __name__ == "__main__":
    inspect_category_samples()