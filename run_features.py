import pandas as pd
import re
from pathlib import Path

print("▶ run_features.py STARTED")

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "data" / "processed" / "validated.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "features.csv"

if not INPUT_PATH.exists():
    raise FileNotFoundError(f"Validated data not found: {INPUT_PATH}")

df = pd.read_csv(INPUT_PATH)

def clean_amount(x):
    if pd.isna(x):
        return None
    x = str(x)
    x = re.sub(r"[^\d\.-]", "", x)
    try:
        return float(x)
    except ValueError:
        return None

df["amount"] = df["amount"].apply(clean_amount)
df = df.dropna(subset=["amount"])

df["month"] = df["date"].astype(str).str[:7]
df["abs_amount"] = df["amount"].abs()

features = (
    df.groupby("month")
    .agg(
        total_spend=("abs_amount", "sum"),
        transaction_count=("abs_amount", "count"),
        avg_transaction=("abs_amount", "mean"),
        max_transaction=("abs_amount", "max"),
    )
    .reset_index()
)

features.to_csv(OUTPUT_PATH, index=False)

print("✅ run_features.py COMPLETED")
