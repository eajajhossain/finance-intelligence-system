import sys
import re
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from ingestion.validator import validate, save_report

print("▶ run_ingestion.py STARTED")

RAW_PATH = BASE_DIR / "data" / "raw" / "financial_transactions.csv"
PROCESSED_PATH = BASE_DIR / "data" / "processed" / "validated.csv"
REPORT_PATH = BASE_DIR / "data" / "reports" / "validation_report.json"

if not RAW_PATH.exists():
    raise FileNotFoundError("❌ data/raw/financial_transactions.csv not found")

# --------------------------------------------------
# LOAD CSV / EXCEL
# --------------------------------------------------
ext = RAW_PATH.suffix.lower()

if ext == ".csv":
    df = pd.read_csv(RAW_PATH)
elif ext in [".xls", ".xlsx"]:
    df = pd.read_excel(RAW_PATH)
else:
    raise ValueError("❌ Only CSV and Excel files are supported")

print("Loaded columns:", list(df.columns))

# Normalize column names
df.columns = [c.lower().strip() for c in df.columns]

# --------------------------------------------------
# COLUMN DETECTION
# --------------------------------------------------
def find_col(possible):
    for p in possible:
        if p in df.columns:
            return p
    return None

date_col = find_col(["date", "transaction date", "txn date"])
desc_col = find_col(["description", "narration", "remarks", "details"])
amount_col = find_col(["amount", "transaction amount", "value"])
debit_col = find_col(["debit", "withdrawal", "dr"])
credit_col = find_col(["credit", "deposit", "cr"])

if not date_col:
    raise ValueError("❌ No date column found")

# --------------------------------------------------
# STANDARDIZE SCHEMA
# --------------------------------------------------
df["date"] = df[date_col]
df["description"] = df[desc_col] if desc_col else "N/A"

def clean_amount(x):
    x = re.sub(r"[^\d\.-]", "", str(x))
    try:
        return float(x)
    except ValueError:
        return None

if amount_col:
    df["amount"] = df[amount_col].apply(clean_amount)
elif debit_col or credit_col:
    df["amount"] = 0.0
    if debit_col:
        df["amount"] -= df[debit_col].apply(clean_amount).fillna(0)
    if credit_col:
        df["amount"] += df[credit_col].apply(clean_amount).fillna(0)
else:
    raise ValueError("❌ No amount / debit / credit column found")

df = df[["date", "description", "amount"]]
df = df.dropna(subset=["amount"])

# --------------------------------------------------
# VALIDATION & SAVE
# --------------------------------------------------
clean_df, report = validate(df)

PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(PROCESSED_PATH, index=False)
save_report(report, REPORT_PATH)

print("✅ Ingestion completed successfully")
