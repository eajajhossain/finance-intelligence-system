import pandas as pd

def safe_divide(numerator, denominator):
    """Avoid division by zero"""
    if denominator == 0 or pd.isna(denominator):
        return 0
    return numerator / denominator


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names"""
    df.columns = [c.lower().strip() for c in df.columns]
    return df


def is_weekend(date: pd.Timestamp) -> int:
    """Return 1 if weekend, else 0"""
    return 1 if date.weekday() >= 5 else 0
