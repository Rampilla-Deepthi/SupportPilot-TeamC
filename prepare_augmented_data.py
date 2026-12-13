from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ORIGINAL_PATH = Path("data/telecom_ml_dataset.csv")
SUPPLEMENTARY_PATH = Path("data/telecom_supplementary_examples.csv")

TRAIN_ORIG_PATH = Path("data/train_original.csv")
TRAIN_AUG_PATH = Path("data/train_augmented.csv")
TEST_ORIG_PATH = Path("data/test_original.csv")


def _clean_text_category_df(df: pd.DataFrame, name: str, required_cols: set[str]) -> pd.DataFrame:
    missing = required_cols - set(df.columns)
    if missing:
        raise KeyError(f"{name} missing required columns: {sorted(missing)}")

    cleaned = df.dropna(subset=["text", "category"]).copy()
    cleaned["text"] = cleaned["text"].astype(str).str.strip()
    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned = cleaned[(cleaned["text"] != "") & (cleaned["category"] != "")]

    if cleaned.empty:
        raise ValueError(f"{name} has no valid rows after cleaning.")

    return cleaned


def prepare_datasets(
    original_path: Path = ORIGINAL_PATH,
    supplementary_path: Path = SUPPLEMENTARY_PATH,
    test_size: float = 0.20,
    random_state: int = 42,
) -> None:
    if not original_path.exists():
        raise FileNotFoundError(f"Original dataset not found: {original_path.resolve()}")
    if not supplementary_path.exists():
        raise FileNotFoundError(f"Supplementary dataset not found: {supplementary_path.resolve()}")

    raw_original = pd.read_csv(original_path)
    raw_supplementary = pd.read_csv(supplementary_path)

    original = _clean_text_category_df(
        raw_original,
        "Original dataset",
        {"text", "category"},
    )
    supplementary = _clean_text_category_df(
        raw_supplementary,
        "Supplementary dataset",
        {"text", "category", "source"},
    )

    class_counts = original["category"].value_counts()
    can_stratify = bool((class_counts >= 2).all()) and original["category"].nunique() > 1

    X_train, X_test, y_train, y_test = train_test_split(
        original["text"],
        original["category"],
        test_size=test_size,
        random_state=random_state,
        stratify=original["category"] if can_stratify else None,
    )

    train_original = pd.DataFrame({
        "text": X_train,
        "category": y_train,
    }).reset_index(drop=True)

    test_original = pd.DataFrame({
        "text": X_test,
        "category": y_test,
    }).reset_index(drop=True)

    supp_subset = supplementary[["text", "category"]].reset_index(drop=True)
    train_augmented = pd.concat(
        [train_original, supp_subset],
        ignore_index=True,
    )

    for out_path in (TRAIN_ORIG_PATH, TRAIN_AUG_PATH, TEST_ORIG_PATH):
        out_path.parent.mkdir(parents=True, exist_ok=True)

    train_original.to_csv(TRAIN_ORIG_PATH, index=False)
    train_augmented.to_csv(TRAIN_AUG_PATH, index=False)
    test_original.to_csv(TEST_ORIG_PATH, index=False)

    print("========== DATA PREPARATION COMPLETE ==========")
    if not can_stratify:
        print("Warning: Stratified split skipped because at least one category had fewer than 2 samples.")
    print(f"Original training examples : {len(train_original)}")
    print(f"Supplementary examples     : {len(supp_subset)}")
    print(f"Augmented training examples: {len(train_augmented)}")
    print(f"Testing examples           : {len(test_original)}")

    print("\nAugmented category distribution:")
    print(train_augmented["category"].value_counts().to_string())


if __name__ == "__main__":
    prepare_datasets()