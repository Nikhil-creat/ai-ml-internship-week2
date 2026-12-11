"""
Generates a Telco-style Customer Churn dataset for Week 2 (Data Cleaning & EDA).

The schema mirrors the public "Telco Customer Churn" dataset (same 21 column names), so the
notebook also works on the real Kaggle CSV by changing DATA_PATH. This copy is SYNTHETIC
(NumPy, seed 2026) and is deliberately dirty: duplicates, missing values, blank strings in
TotalCharges, impossible tenure values, extreme charges and inconsistent text.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
n = 3500
yn = lambda p: np.where(rng.random(n) < p, "Yes", "No")

contract = rng.choice(["Month-to-month", "One year", "Two year"], n, p=[0.55, 0.21, 0.24])
tenure = np.clip(rng.gamma(1.6, 18, n), 1, 72).astype(int)
tenure = np.where(contract == "Two year", np.clip(tenure + 20, 1, 72), tenure)
tenure = np.where(contract == "One year", np.clip(tenure + 10, 1, 72), tenure)
tenure[rng.choice(n, 11, replace=False)] = 0

phone = yn(0.9)
internet = rng.choice(["DSL", "Fiber optic", "No"], n, p=[0.34, 0.44, 0.22])
no_net = internet == "No"
svc = {}
for col, p in [("OnlineSecurity", .30), ("OnlineBackup", .35), ("DeviceProtection", .35),
               ("TechSupport", .30), ("StreamingTV", .45), ("StreamingMovies", .45)]:
    v = yn(p).astype(object); v[no_net] = "No internet service"; svc[col] = v
multi = yn(0.42).astype(object); multi[phone == "No"] = "No phone service"
pay = rng.choice(["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
                 n, p=[0.34, 0.23, 0.22, 0.21])
paperless = yn(0.6); senior = (rng.random(n) < 0.16).astype(int)

monthly = (np.where(phone == "Yes", 20, 0) + np.select([internet == "DSL", internet == "Fiber optic"], [25, 55], 0)
           + 8 * (multi == "Yes") + sum(5 * (svc[c] == "Yes") for c in ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"])
           + 10 * (svc["StreamingTV"] == "Yes") + 10 * (svc["StreamingMovies"] == "Yes") + rng.normal(0, 3, n))
monthly = np.round(np.clip(monthly, 18.25, 120), 2)
total = np.round(tenure * monthly * rng.uniform(0.95, 1.05, n), 2)

z = (-0.9 + 1.1 * (contract == "Month-to-month") - 1.2 * (contract == "Two year") + 0.7 * (internet == "Fiber optic")
     - 0.035 * tenure + 0.012 * (monthly - 65) + 0.6 * (pay == "Electronic check")
     - 0.5 * (svc["TechSupport"] == "Yes") - 0.4 * (svc["OnlineSecurity"] == "Yes") + 0.3 * senior + 0.2 * (paperless == "Yes"))
churn = np.where(rng.random(n) < 1 / (1 + np.exp(-z)), "Yes", "No")

df = pd.DataFrame({
    "customerID": [f"{rng.integers(1000, 9999)}-{''.join(rng.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 5))}" for _ in range(n)],
    "gender": rng.choice(["Male", "Female"], n), "SeniorCitizen": senior, "Partner": yn(0.48), "Dependents": yn(0.30),
    "tenure": tenure, "PhoneService": phone, "MultipleLines": multi, "InternetService": internet, **svc,
    "Contract": contract, "PaperlessBilling": paperless, "PaymentMethod": pay,
    "MonthlyCharges": monthly, "TotalCharges": total.astype(object), "Churn": churn,
})
df.loc[df.tenure == 0, "TotalCharges"] = " "            # same quirk as the real Telco data (blank string)
df["customerID"] = df["customerID"] + "-" + df.index.astype(str)  # keep ids unique before duplicates

# ---- make it dirty ----
df.loc[rng.choice(n, 70, replace=False), "MonthlyCharges"] = np.nan
df.loc[rng.choice(n, 50, replace=False), "PaymentMethod"] = np.nan
df.loc[rng.choice(n, 35, replace=False), "InternetService"] = np.nan
df.loc[rng.choice(n, 6, replace=False), "MonthlyCharges"] = [250, 310, 399, 275, 450, 340]
df.loc[rng.choice(n, 5, replace=False), "tenure"] = [150, 200, 180, 250, 130]
i = rng.choice(n, 60, replace=False)
df.loc[i[:30], "PaymentMethod"] = df.loc[i[:30], "PaymentMethod"].str.lower()
df.loc[i[30:], "Contract"] = df.loc[i[30:], "Contract"] + " "
df = pd.concat([df, df.sample(30, random_state=3)], ignore_index=True)
df = df.sample(frac=1, random_state=11).reset_index(drop=True)
df.to_csv("customer_churn_raw.csv", index=False)
print(df.shape, "churn rate:", round((churn == "Yes").mean() * 100, 1), "%")
