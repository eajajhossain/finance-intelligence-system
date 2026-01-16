import pandas as pd
from utils.logger import get_logger

logger = get_logger("DataLoader")

def load_data(path: str) -> pd.DataFrame:
    logger.info(f"Loading data from {path}")
    df = pd.read_csv(path)
    logger.info(f"Loaded {len(df)} rows")
    return df
