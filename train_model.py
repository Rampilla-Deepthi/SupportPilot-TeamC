from pathlib import Path
import re
import pandas as pd

RAW_DATA_PATH = Path("data/Comcast.csv")
CLEANED_DATA_PATH = Path("data/Comcast_cleaned.csv")
ML_DATA_PATH = Path("data/telecom_ml_dataset.csv")

CATEGORY_RULES = [
    (
        "Data Caps & Usage",
        [
            "data cap",
            "usage cap",
            "data limit",
            "download cap",
            "data usage",
            "data allowance",
            "bandwidth cap",
            "overage",
            "data internet usage",
            "usage",
        ],
    ),
    (
        "Billing & Payments",
        [
            "bill",
            "billing",
            "payment",
            "pmts",
            "charge",
            "overbill",
            "refund",
            "fee",
            "price",
            "pricing",
            "rate",
            "overpay",
            "over payment",
            "over paying",
            "overpaying",
            "cost",
            "monthly bill",
            "double-billing",
            "double billing",
            "owes",
            "owed",
            "credit",
            "rental",
            "rent",
            "not getting what i am paying",
            "added service",
            "unauthorized",
            "collections agency",
            "forced bundling",
            "bundle services",
            "bundling",
            "advertised price",
            "changed my account plan",
            "setup stuff",
            "things we didn't order",
        ],
    ),
    (
        "Internet Speed",
        [
            "slow",
            "speed",
            "throttl",
            "bandwidth",
            "poor internet",
            "promised speeds",
        ],
    ),
    (
        "Network Connectivity",
        [
            "outage",
            "disconnect",
            "no internet",
            "no service",
            "not working",
            "connectivity",
            "connection",
            "internet down",
            "intermittent",
            "interruption",
            "disruption",
            "freezes up",
            "unavailable",
            "availability",
            "broadband",
            "degraded service",
            "failure to provide service",
            "failure to deliver service",
            "spotty",
            "lack of service",
            "without service",
            "failure to supply",
            "internet out",
            "refuses service",
            "disrupted internet service",
            "service that didn't work",
            "connecting the service",
        ],
    ),
    (
        "Customer Service",
        [
            "customer service",
            "customer support",
            "support",
            "agent",
            "representative",
            "troubleshoot",
            "waiting time",
            "waiting times",
            "never resolved",
            "unable to cancel",
            "refuses to cancel",
            "cancel my service",
            "poor treatment",
            "schedule a future service stoppage",
            "written notice of termination",
            "refusal to recognize",
        ],
    ),
]


def _compile_rules(rules: list[tuple[str, list[str]]]) -> list[tuple[str, list[re.Pattern]]]:
    compiled = []
    for category, keywords in rules:
        patterns = []
        seen = set()
        for kw in keywords:
            norm_kw = re.sub(r"\s+", " ", kw.strip().lower())
            if not norm_kw or norm_kw in seen:
                continue
            seen.add(norm_kw)
            escaped = re.escape(norm_kw)
            patterns.append(re.compile(rf"(?<!\w){escaped}(?!\w)"))
        compiled.append((category, patterns))
    return compiled


COMPILED_RULES = _compile_rules(CATEGORY_RULES)


def _normalize_complaint(value) -> str:
    if pd.isna(value):
        return ""
    text = str(value).lower().strip()
    return re.sub(r"\s+", " ", text)


def classify_complaint(text) -> str:
    normalized = _normalize_complaint(text)
    if not normalized:
        return "Other / Human Review"

    for category, patterns in COMPILED_RULES:
        if any(pattern.search(normalized) for pattern in patterns):
            return category

    return "Other / Human Review"


def run_pipeline(
    raw_path: Path = RAW_DATA_PATH,
    cleaned_path: Path = CLEANED_DATA_PATH,
    ml_path: Path = ML_DATA_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not raw_path.exists():
        raise FileNotFoundError(f"Original dataset not found at: {raw_path.resolve()}")

    df = pd.read_csv(raw_path)
    required_cols = {"Customer Complaint"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        raise KeyError(f"Missing required columns: {sorted(missing_cols)}")

    print("Original Dataset Loaded Successfully!")
    print(f"Dataset Shape: {df.shape}")

    df = df.copy()
    df["Category"] = df["Customer Complaint"].apply(classify_complaint)

    print("\n========== CATEGORY DISTRIBUTION ==========")
    print(df["Category"].value_counts().to_string())

    print("\n========== CATEGORY PERCENTAGES ==========")
    print((df["Category"].value_counts(normalize=True) * 100).round(2).to_string())

    print("\n========== SAMPLE COMPLAINTS ==========")
    for category in df["Category"].unique():
        print(f"\n--- {category} ---")
        samples = df.loc[df["Category"] == category, "Customer Complaint"].dropna().head(10)
        for complaint in samples:
            print(f"- {complaint}")

    print("\n========== DATASET QUALITY CHECK ==========")
    print("\nOriginal Dataset Shape:")
    print(df.shape)

    print("\nMissing Values:")
    print(df.isnull().sum().to_string())

    print("\nExact Duplicate Rows:")
    print(int(df.duplicated().sum()))

    print("\nDuplicate Complaint Texts:")
    print(int(df["Customer Complaint"].duplicated().sum()))

    empty_count = int(
        df["Customer Complaint"]
        .dropna()
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )
    print("\nEmpty Complaint Texts:")
    print(empty_count)

    print("\nComplaint Text Length Statistics:")
    print(df["Customer Complaint"].dropna().astype(str).str.len().describe().to_string())

    print("\n========== REPEATED COMPLAINT EXAMPLES ==========")
    duplicates = df[df["Customer Complaint"].notna() & df["Customer Complaint"].duplicated(keep=False)]
    preview_cols = [col for col in ["Ticket #", "Customer Complaint", "Status"] if col in duplicates.columns]
    if preview_cols and not duplicates.empty:
        print(duplicates[preview_cols].head(20).to_string(index=False))
    else:
        print("No repeated complaints or preview columns found.")

    print("\n========== DATASET CLEANING ==========")
    cleaned_df = df.copy()
    cleaned_df["Customer Complaint"] = cleaned_df["Customer Complaint"].apply(_normalize_complaint)
    cleaned_df["Category"] = cleaned_df["Category"].astype(str).str.strip()

    for out_path in (cleaned_path, ml_path):
        out_path.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(cleaned_path, index=False)
    print("\nDataset cleaning completed!")
    print(f"Original records: {len(df)}")
    print(f"Cleaned records : {len(cleaned_df)}")
    print(f"Cleaned Dataset Shape: {cleaned_df.shape}")
    print(f"Saved file: {cleaned_path.resolve()}")

    print("\n========== VERIFY CLEANED DATASET ==========")
    print("Cleaned file loaded successfully!")
    print(f"Shape: {cleaned_df.shape}")
    print("\nFirst 5 cleaned complaints:")
    print(cleaned_df[["Customer Complaint", "Category"]].head().to_string())
    print("\nCategory counts:")
    print(cleaned_df["Category"].value_counts().to_string())

    print("\n========== PREPARING ML DATASET ==========")
    ml_df = cleaned_df[["Customer Complaint", "Category"]].rename(
        columns={"Customer Complaint": "text", "Category": "category"}
    )
    ml_df = ml_df.dropna(subset=["text", "category"]).copy()
    ml_df["text"] = ml_df["text"].astype(str).str.strip()
    ml_df["category"] = ml_df["category"].astype(str).str.strip()
    ml_df = ml_df[(ml_df["text"] != "") & (ml_df["category"] != "")].reset_index(drop=True)

    ml_df.to_csv(ml_path, index=False)
    print("ML dataset prepared successfully!")
    print(f"Shape: {ml_df.shape}")
    print(f"Columns: {ml_df.columns.tolist()}")
    print("\nCategory distribution:")
    print(ml_df["category"].value_counts().to_string())
    print("\nFirst 5 rows:")
    print(ml_df.head().to_string())
    print(f"\nSaved: {ml_path.resolve()}")

    return cleaned_df, ml_df


if __name__ == "__main__":
    run_pipeline()