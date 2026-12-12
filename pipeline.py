"""
Reusable, production-style preprocessing pipeline for the Customer Churn data (Week 2).

Usage:
    python pipeline.py --input customer_churn_raw.csv --outdir .

It reproduces exactly what the notebook does step by step, so the same cleaning can be
re-run on any new file with the same schema (for example the real Kaggle Telco CSV).
"""
import argparse
import json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

SERVICE_COLS = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]
SCALE_COLS = ["tenure", "MonthlyCharges", "TotalCharges", "num_services", "avg_monthly_spend"]
PAYMENT_METHODS = {"electronic check": "Electronic check", "mailed check": "Mailed check",
                   "bank transfer (automatic)": "Bank transfer (automatic)", "credit card (automatic)": "Credit card (automatic)"}
MAX_TENURE = 72  # the data covers at most 72 months, anything above is an entry error


def clean_churn(raw: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicates, fix types/text, impute missing values, treat outliers, add features."""
    df = raw.drop_duplicates().reset_index(drop=True)

    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    for c in df.select_dtypes(exclude="number").columns.drop("customerID"):
        df[c] = df[c].astype("string").str.strip()
    df["PaymentMethod"] = df["PaymentMethod"].replace(PAYMENT_METHODS)
    df[SERVICE_COLS] = df[SERVICE_COLS].replace("No internet service", "No")
    df["MultipleLines"] = df["MultipleLines"].replace("No phone service", "No")

    df.loc[(df["tenure"] == 0) & df["TotalCharges"].isna(), "TotalCharges"] = 0
    for c in ["PaymentMethod", "InternetService"]:
        df[c] = df[c].fillna(df[c].mode()[0])
    df["MonthlyCharges"] = df["MonthlyCharges"].fillna(df.groupby("InternetService")["MonthlyCharges"].transform("median"))

    bad_tenure = df["tenure"] > MAX_TENURE
    df.loc[bad_tenure, "tenure"] = np.nan
    df["tenure"] = df["tenure"].fillna(df["tenure"].median())
    q1, q3 = df["MonthlyCharges"].quantile([0.25, 0.75])
    df["MonthlyCharges"] = df["MonthlyCharges"].clip(upper=q3 + 1.5 * (q3 - q1))
    df["TotalCharges"] = np.where(bad_tenure, (df["tenure"] * df["MonthlyCharges"]).round(2), df["TotalCharges"])

    df["tenure_group"] = pd.cut(df["tenure"], bins=[-1, 12, 24, 48, 72], labels=["0-12", "13-24", "25-48", "49-72"]).astype(str)
    df["num_services"] = (df[["PhoneService", "MultipleLines"] + SERVICE_COLS] == "Yes").sum(axis=1)
    df["avg_monthly_spend"] = np.where(df["tenure"] > 0, df["TotalCharges"] / df["tenure"].replace(0, np.nan), df["MonthlyCharges"]).round(2)
    df["is_autopay"] = df["PaymentMethod"].str.contains("automatic").map({True: "Yes", False: "No"})
    return df


def encode_and_scale(clean: pd.DataFrame):
    """One-hot / binary encode and standardise numeric features. Returns (dataframe, fitted scaler)."""
    enc = clean.drop(columns="customerID").copy()
    binary = ["Partner", "Dependents", "PhoneService", "MultipleLines", "PaperlessBilling", "is_autopay", "Churn"] + SERVICE_COLS
    for c in binary:
        enc[c] = enc[c].map({"Yes": 1, "No": 0}).astype(int)
    enc["gender"] = enc["gender"].map({"Male": 1, "Female": 0}).astype(int)
    enc = enc.rename(columns={"gender": "gender_Male"})
    enc = pd.get_dummies(enc, columns=["InternetService", "Contract", "PaymentMethod", "tenure_group"], drop_first=True, dtype=int)
    scaler = StandardScaler()
    enc[SCALE_COLS] = scaler.fit_transform(enc[SCALE_COLS])
    return enc, scaler


def main():
    ap = argparse.ArgumentParser(description="Clean and preprocess customer churn data")
    ap.add_argument("--input", default="customer_churn_raw.csv")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    raw = pd.read_csv(args.input)
    clean = clean_churn(raw)
    prep, _ = encode_and_scale(clean)
    clean.to_csv(f"{args.outdir}/customer_churn_cleaned.csv", index=False)
    prep.to_csv(f"{args.outdir}/customer_churn_preprocessed.csv", index=False)
    print(json.dumps({"raw_shape": raw.shape, "clean_shape": clean.shape, "preprocessed_shape": prep.shape,
                      "missing_after": int(clean.isna().sum().sum()), "duplicates_after": int(clean.duplicated().sum())}))


if __name__ == "__main__":
    main()
