import streamlit as st
import pandas as pd
import os
import subprocess
import json
import sys
from pathlib import Path

from PIL import Image
import pytesseract
import pdfplumber

# --------------------------------------------------
# BASIC SETUP
# --------------------------------------------------
st.set_page_config(page_title="Finance Intelligence System", layout="wide")
st.title("💰 Finance Intelligence System")

st.write(
    """
    Upload financial data as **CSV, Excel, PDF bank statement, or image**.
    The system will extract transactions and run the full ML pipeline.
    """
)

# --------------------------------------------------
# PROJECT PATHS (CRITICAL FIX)
# --------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_EXEC = sys.executable

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"

RAW_CSV_PATH = RAW_DIR / "financial_transactions.csv"
FEATURES_PATH = PROCESSED_DIR / "features.csv"
FINAL_PATH = PROCESSED_DIR / "final_decisions.csv"
REPORT_PATH = REPORTS_DIR / "validation_report.json"

# --------------------------------------------------
# ENSURE DIRECTORIES EXIST
# --------------------------------------------------
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------
uploaded_file = st.file_uploader(
    "Upload file",
    type=["csv", "xlsx", "pdf", "png", "jpg", "jpeg"]
)

def extract_from_pdf(file) -> pd.DataFrame:
    rows = []
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            table = page.extract_table()
            if table:
                headers = table[0]
                for row in table[1:]:
                    rows.append(dict(zip(headers, row)))
    return pd.DataFrame(rows)

def extract_from_image(file) -> pd.DataFrame:
    image = Image.open(file)
    text = pytesseract.image_to_string(image)
    lines = [l.split() for l in text.split("\n") if len(l.split()) >= 3]
    return pd.DataFrame(lines, columns=["date", "description", "amount"])

# --------------------------------------------------
# HANDLE UPLOAD
# --------------------------------------------------
if uploaded_file:
    file_ext = uploaded_file.name.split(".")[-1].lower()

    if file_ext == "csv":
        df = pd.read_csv(uploaded_file)
    elif file_ext == "xlsx":
        df = pd.read_excel(uploaded_file)
    elif file_ext == "pdf":
        st.info("Extracting data from PDF...")
        df = extract_from_pdf(uploaded_file)
    elif file_ext in ["png", "jpg", "jpeg"]:
        st.info("Running OCR on image...")
        df = extract_from_image(uploaded_file)
    else:
        st.error("Unsupported file format")
        st.stop()

    if df.empty:
        st.error("No data could be extracted")
        st.stop()

    df.to_csv(RAW_CSV_PATH, index=False)
    st.success("File uploaded and saved successfully")

    # --------------------------------------------------
    # RUN PIPELINE (REAL FIX)
    # --------------------------------------------------
    if st.button("🚀 Let's see your Hawabaji report"):
        try:
            with st.spinner("Running ingestion & validation..."):
                subprocess.run(
                    [PYTHON_EXEC, str(PROJECT_ROOT / "run_ingestion.py")],
                    check=True,
                )

            with st.spinner("Running feature engineering..."):
                subprocess.run(
                    [PYTHON_EXEC, str(PROJECT_ROOT / "run_features.py")],
                    check=True,
                )

            with st.spinner("Running anomaly detection..."):
                subprocess.run(
                    [PYTHON_EXEC, str(PROJECT_ROOT / "models" / "train_anomaly.py")],
                    check=True,
                )

            with st.spinner("Generating explanations & decisions..."):
                subprocess.run(
                    [
                        PYTHON_EXEC,
                        str(PROJECT_ROOT / "explainability" / "decision_engine.py"),
                    ],
                    check=True,
                )

            st.success("✅ Full pipeline executed successfully")

        except subprocess.CalledProcessError as e:
            st.error("❌ Pipeline failed")
            st.code(str(e))
            st.stop()

# --------------------------------------------------
# OUTPUTS (THIS MAKES IT A PRODUCT)
# --------------------------------------------------
st.markdown("---")
st.header("📊 Results")

if REPORT_PATH.exists():
    st.subheader("📋 Validation Report")
    with open(REPORT_PATH) as f:
        st.json(json.load(f))

if FEATURES_PATH.exists():
    st.subheader("📈 Monthly Spending")
    df_feat = pd.read_csv(FEATURES_PATH)
    st.line_chart(df_feat["total_spend"].abs())
    st.dataframe(df_feat)

if FINAL_PATH.exists():
    st.subheader("💡 Recommendations")
    df_final = pd.read_csv(FINAL_PATH)
    st.dataframe(df_final)

    st.download_button(
        "⬇ Download Final Report",
        df_final.to_csv(index=False),
        "finance_report.csv",
        "text/csv",
    )
