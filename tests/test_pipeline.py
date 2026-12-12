"""Run with:  python -m pytest -q"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline import clean_churn, encode_and_scale, SCALE_COLS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = pd.read_csv(os.path.join(ROOT, "customer_churn_raw.csv"))


def test_cleaning_removes_all_problems():
    clean = clean_churn(RAW)
    assert clean.isna().sum().sum() == 0
    assert clean.duplicated().sum() == 0
    assert clean["tenure"].between(0, 72).all()
    assert pd.api.types.is_numeric_dtype(clean["TotalCharges"])
    assert set(clean["Contract"]) == {"Month-to-month", "One year", "Two year"}
    assert clean["PaymentMethod"].nunique() == 4


def test_encoding_is_fully_numeric_and_scaled():
    prep, _ = encode_and_scale(clean_churn(RAW))
    assert all(pd.api.types.is_numeric_dtype(t) for t in prep.dtypes)
    assert prep[SCALE_COLS].mean().abs().max() < 1e-9
    assert set(prep["Churn"].unique()) == {0, 1}


def test_pipeline_matches_notebook_output():
    """The reusable pipeline must reproduce the cleaned file produced by the notebook."""
    nb = pd.read_csv(os.path.join(ROOT, "customer_churn_cleaned.csv"))
    out = clean_churn(RAW)
    assert nb.shape == out.shape
    assert nb["Churn"].eq("Yes").sum() == out["Churn"].eq("Yes").sum()
    assert abs(nb["MonthlyCharges"].sum() - out["MonthlyCharges"].sum()) < 1e-6
