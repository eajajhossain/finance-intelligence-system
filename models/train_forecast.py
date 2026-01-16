import pandas as pd
from sklearn.linear_model import LinearRegression
import joblib
from utils.logger import get_logger

logger = get_logger("ForecastModel")

df = pd.read_csv("data/processed/features.csv")

df["month_index"] = range(len(df))

X = df[["month_index"]]
y = df["total_spend"].abs()

model = LinearRegression()
model.fit(X, y)

joblib.dump(model, "models/forecast_model.pkl")

logger.info("Forecast model trained successfully")
