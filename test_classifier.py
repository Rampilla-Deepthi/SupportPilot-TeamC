
import pandas as pd

df = pd.read_csv("data/telecom_ml_dataset.csv")

categories = [
    "Data Caps & Usage",
    "Customer Service",
    "Network Connectivity"
]

for category in categories:

    print("\n" + "=" * 55)
    print("CATEGORY:", category)
    print("=" * 55)

    examples = df[df["category"] == category]["text"]

    print("Total examples:", len(examples))

    for i, complaint in enumerate(examples.head(20), start=1):
        print(f"{i}. {complaint}")
