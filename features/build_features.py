import pandas as pd
from features.aggregations import monthly_aggregation
from utils.helpers import is_weekend
from utils.logger import get_logger

logger = get_logger("FeatureBuilder")

def build_features(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df = df.sort_values("date")

    logger.info("Creating time features")
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = df["date"].apply(is_weekend)

    logger.info("Creating rolling features")
    df["rolling_7d"] = df["amount"].rolling(7).mean()
    df["rolling_30d"] = df["amount"].rolling(30).mean()

    logger.info("Creating velocity feature")
    df["tx_velocity"] = df.groupby(df["date"].dt.date)["amount"].transform("count")

    logger.info("Creating monthly aggregates")
    monthly = monthly_aggregation(df)

    return monthly
