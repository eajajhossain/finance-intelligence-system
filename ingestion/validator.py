import pandas as pd

def validate(df: pd.DataFrame):
    report = {
        "initial_rows": len(df),
        "missing_values": df.isna().sum().to_dict(),
        "final_rows": None,
    }

    # Basic cleaning
    df = df.dropna().copy()

    report["final_rows"] = len(df)

    # REQUIRED: return BOTH df and report
    return df, report


def save_report(report: dict, path):
    import json
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
