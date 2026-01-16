import pandas as pd
from sklearn.ensemble import IsolationForest
from pathlib import Path
import mlflow
import mlflow.sklearn

print("▶ train_anomaly.py STARTED")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "features.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "anomaly_output.csv"

df = pd.read_csv(DATA_PATH)

FEATURE_COLS = ["total_spend", "transaction_count", "avg_transaction"]
X = df[FEATURE_COLS]

# ---------------- MLflow START ----------------
mlflow.set_experiment("finance-anomaly-detection")

with mlflow.start_run():
    # Hyperparameters
    contamination = 0.15
    n_estimators = 200

    model = IsolationForest(
        contamination=contamination,
        n_estimators=n_estimators,
        random_state=42
    )

    model.fit(X)

    df["anomaly_flag"] = model.predict(X)
    df["anomaly_score"] = model.decision_function(X)

    # Simple metric
    anomaly_rate = (df["anomaly_flag"] == -1).mean()

    # Log params & metrics
    mlflow.log_param("model", "IsolationForest")
    mlflow.log_param("contamination", contamination)
    mlflow.log_param("n_estimators", n_estimators)
    mlflow.log_metric("anomaly_rate", anomaly_rate)

    # Save outputs
    df.to_csv(OUTPUT_PATH, index=False)
    mlflow.log_artifact(str(OUTPUT_PATH))

    # Save model
    mlflow.sklearn.log_model(model, "model")

print("✅ train_anomaly.py COMPLETED")
