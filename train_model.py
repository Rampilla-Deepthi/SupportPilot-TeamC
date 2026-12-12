
import pandas as pd

# ==========================================
# 1. LOAD ORIGINAL DATASET
# ==========================================

df = pd.read_csv("data/Comcast.csv")

print("Original Dataset Loaded Successfully!")
print("Dataset Shape:", df.shape)


# ==========================================
# 2. COMPLAINT CATEGORY CLASSIFICATION
# ==========================================

def classify_complaint(text):

    text = str(text).lower().strip()

    # 1. Data Caps and Usage
    if any(word in text for word in [
        "data cap", "data caps", "usage cap",
        "usage caps", "data limit", "data limits",
        "download cap", "download caps",
        "data usage", "data allowance",
        "bandwidth cap", "overage",
        "data internet usage", "usage"
    ]):
        return "Data Caps & Usage"

    # 2. Billing and Payments
    elif any(word in text for word in [
        "bill", "billing", "payment", "pmts",
        "charge", "overbill", "refund",
        "fee", "price", "pricing", "rate",
        "overpay", "over payment", "cost",
        "monthly bill", "double-billing",
        "double billing", "owes", "owed",
        "credit", "rental", "rent",
        "not getting what i am paying",
        "added service", "unauthorized",
        "over paying", "overpaying",
        "collections agency", "forced bundling",
        "bundle services", "bundling",
        "advertised price", "changed my account plan",
        "setup stuff", "things we didn't order"
    ]):
        return "Billing & Payments"

    # 3. Internet Speed
    elif any(word in text for word in [
        "slow", "speed", "throttl",
        "bandwidth", "poor internet",
        "promised speeds"
    ]):
        return "Internet Speed"

    # 4. Network Connectivity
    elif any(word in text for word in [
        "outage", "disconnect", "no internet",
        "no service", "not working",
        "connectivity", "connection",
        "internet down", "intermittent",
        "interruption", "disruption",
        "freezes up", "unavailable",
        "availability", "broadband",
        "degraded service", "failure to provide service",
        "failure to deliver service", "spotty",
        "lack of service", "without service",
        "failure to supply", "internet out",
        "refuses service", "disrupted internet service",
        "service that didn't work",
        "connecting the service"
    ]):
        return "Network Connectivity"

    # 5. Customer Service
    elif any(word in text for word in [
        "customer service", "customer support",
        "support", "agent", "representative",
        "troubleshoot", "waiting time",
        "waiting times", "never resolved",
        "unable to cancel", "refuses to cancel",
        "cancel my service", "poor treatment",
        "schedule a future service stoppage",
        "written notice of termination",
        "refusal to recognize"
    ]):
        return "Customer Service"

    # 6. Other / Human Review
    else:
        return "Other / Human Review"


# Apply classification rules
df["Category"] = df["Customer Complaint"].apply(
    classify_complaint
)


# ==========================================
# 3. CATEGORY DISTRIBUTION
# ==========================================

print("\n========== CATEGORY DISTRIBUTION ==========")

print(df["Category"].value_counts())

print("\n========== CATEGORY PERCENTAGES ==========")

print(
    (df["Category"].value_counts(normalize=True) * 100)
    .round(2)
)


# ==========================================
# 4. SAMPLE COMPLAINTS BY CATEGORY
# ==========================================

print("\n========== SAMPLE COMPLAINTS ==========")

for category in df["Category"].unique():

    print(f"\n--- {category} ---")

    samples = df[df["Category"] == category]

    for complaint in samples["Customer Complaint"].head(10):
        print("-", complaint)


# ==========================================
# 5. DATASET QUALITY CHECK
# ==========================================

print("\n========== DATASET QUALITY CHECK ==========")

print("\nOriginal Dataset Shape:")
print(df.shape)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nExact Duplicate Rows:")
print(df.duplicated().sum())

print("\nDuplicate Complaint Texts:")
print(df["Customer Complaint"].duplicated().sum())

print("\nEmpty Complaint Texts:")

print(
    df["Customer Complaint"]
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

print("\nComplaint Text Length Statistics:")

print(
    df["Customer Complaint"]
    .astype(str)
    .str.len()
    .describe()
)


# ==========================================
# 6. INSPECT REPEATED COMPLAINTS
# ==========================================

print("\n========== REPEATED COMPLAINT EXAMPLES ==========")

duplicates = df[
    df["Customer Complaint"].duplicated(keep=False)
]

print(
    duplicates[
        ["Ticket #", "Customer Complaint", "Status"]
    ].head(20).to_string(index=False)
)



# ==========================================
# 7. CLEAN THE DATASET
# ==========================================

print("\n========== DATASET CLEANING ==========")

# Create a separate copy
cleaned_df = df.copy()

# Normalize complaint text
cleaned_df["Customer Complaint"] = (
    cleaned_df["Customer Complaint"]
    .astype(str)
    .str.lower()
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
)

# Normalize category text
cleaned_df["Category"] = (
    cleaned_df["Category"]
    .astype(str)
    .str.strip()
)

# Save cleaned dataset
cleaned_df.to_csv(
    "data/Comcast_cleaned.csv",
    index=False
)

print("\nDataset cleaning completed!")

print("Original records:", len(df))
print("Cleaned records:", len(cleaned_df))

print("\nCleaned Dataset Shape:")
print(cleaned_df.shape)

print("\nSaved file: data/Comcast_cleaned.csv")
# ==========================================
# 8. VERIFY CLEANED DATASET
# ==========================================

print("\n========== VERIFY CLEANED DATASET ==========")

cleaned_check = pd.read_csv("data/Comcast_cleaned.csv")

print("Cleaned file loaded successfully!")
print("Shape:", cleaned_check.shape)

print("\nFirst 5 cleaned complaints:")
print(cleaned_check[["Customer Complaint", "Category"]].head())

print("\nCategory counts:")
print(cleaned_check["Category"].value_counts())
# ==========================================
# 9. PREPARE ML DATASET
# ==========================================

print("\n========== PREPARING ML DATASET ==========")

ml_df = cleaned_check[[
    "Customer Complaint",
    "Category"
]].copy()

# Rename columns for easier ML processing
ml_df.columns = ["text", "category"]

# Remove any empty text or category rows
ml_df = ml_df.dropna(subset=["text", "category"])

ml_df["text"] = ml_df["text"].astype(str).str.strip()
ml_df["category"] = ml_df["category"].astype(str).str.strip()

ml_df = ml_df[
    (ml_df["text"] != "") &
    (ml_df["category"] != "")
]

# Save model-specific dataset
ml_df.to_csv("data/telecom_ml_dataset.csv", index=False)

print("ML dataset prepared successfully!")
print("Shape:", ml_df.shape)

print("\nColumns:")
print(ml_df.columns.tolist())

print("\nCategory distribution:")
print(ml_df["category"].value_counts())

print("\nFirst 5 rows:")
print(ml_df.head())

print("\nSaved: data/telecom_ml_dataset.csv")