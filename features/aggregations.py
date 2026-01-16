import pandas as pd
from utils.helpers import safe_divide

def monthly_aggregation(df: pd.DataFrame) -> pd.DataFrame:
    df["month"] = df["date"].dt.to_period("M")

    monthly = df.groupby("month").agg(
        total_spend=("amount", lambda x: x[x < 0].sum()),
        total_income=("amount", lambda x: x[x > 0].sum()),
        transaction_count=("amount", "count"),
        avg_transaction=("amount", "mean")
    ).reset_index()

    monthly["spend_income_ratio"] = monthly.apply(
        lambda x: safe_divide(abs(x["total_spend"]), x["total_income"]),
        axis=1
    )

    return monthly
