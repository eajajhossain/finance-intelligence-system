import pandas as pd
from pathlib import Path

print("▶ decision_engine.py STARTED")

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "processed" / "anomaly_output.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "final_decisions.csv"

df = pd.read_csv(INPUT_PATH)

def explain(row):
    if row["anomaly_flag"] == -1:
        return "Spending unusually high compared to past behavior"
    return "Spending within normal range"

def recommend(row):
    if row["anomaly_flag"] == -1:
        return "Reduce discretionary spending next month"
    return "No action needed"

df["explanation"] = df.apply(explain, axis=1)
df["recommendation"] = df.apply(recommend, axis=1)

df.to_csv(OUTPUT_PATH, index=False)

print("✅ decision_engine.py COMPLETED")
