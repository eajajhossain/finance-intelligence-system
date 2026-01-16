import pandas as pd
from utils.logger import get_logger

logger = get_logger("DriftMonitor")

df = pd.read_csv("data/processed/features.csv")

drift = df["total_spend"].pct_change().abs().mean()
logger.info(f"Average monthly spend drift: {round(drift, 3)}")
