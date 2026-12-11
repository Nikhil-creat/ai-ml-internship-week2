# Data Preprocessing Documentation – Week 2

**Dataset:** Customer Churn (Telco-style schema), `customer_churn_raw.csv`, 3530 rows × 21 columns
**Target:** `Churn` (Yes / No)
**Output files:** `customer_churn_cleaned.csv` (readable, 3500 × 25) and `customer_churn_preprocessed.csv` (encoded + scaled, 3500 × 30)

## Pipeline summary
| # | Step | Problem found | Action | Reason |
|---|---|---|---|---|
| 1 | Remove duplicates | 30 exact duplicate rows | `drop_duplicates()` | duplicates bias statistics and leak across train/test |
| 2 | Fix data types | `TotalCharges` stored as text, contains blank strings | `pd.to_numeric(errors="coerce")` | numeric column must be numeric |
| 3 | Fix text | 8 spellings of 4 payment methods; trailing spaces in `Contract` | `strip()` + standard capitalisation | same category was counted as several |
| 4 | Merge categories | `No internet service`, `No phone service` | replaced with `No` | duplicate information already held by `InternetService` / `PhoneService` |
| 5 | Missing values | `TotalCharges` 11, `InternetService` 35, `PaymentMethod` 50, `MonthlyCharges` 70 | see below | each column treated by its meaning |
| 6 | Outliers | 5 impossible `tenure` (> 72), 6 extreme `MonthlyCharges` (250 to 450) | see below | domain rule + IQR / Z-score detection |
| 7 | Feature engineering | – | `tenure_group`, `num_services`, `avg_monthly_spend`, `is_autopay` | capture business logic |
| 8 | Encoding | text categories | binary map (1/0) and one-hot (`drop_first=True`) | models need numbers; drop_first avoids the dummy trap |
| 9 | Scaling | very different ranges | `StandardScaler` on 5 numeric features | comparable scale |

## Missing value strategy
- `TotalCharges` with `tenure = 0` → **0** (nothing billed yet)
- `InternetService`, `PaymentMethod` → **mode**
- `MonthlyCharges` → **median of its InternetService group** (price depends on the plan)

## Outlier strategy
- **Detection:** IQR rule (1.5 × IQR) and Z-score (|z| > 3)
- `tenure > 72` → impossible (the data covers at most 72 months) → set to NaN, filled with median, `TotalCharges` recomputed
- `MonthlyCharges` above the IQR fence (153.68) → **capped (winsorized)** instead of deleting rows

## Encoding details
- Binary (Yes/No → 1/0): `Partner`, `Dependents`, `PhoneService`, `MultipleLines`, `PaperlessBilling`, `is_autopay`, 6 service columns, `Churn`
- `gender` → `gender_Male` (1/0)
- One-hot: `InternetService`, `Contract`, `PaymentMethod`, `tenure_group`
- `customerID` dropped (identifier)

## Scaling details
`StandardScaler` (mean 0, std 1) on: `tenure`, `MonthlyCharges`, `TotalCharges`, `num_services`, `avg_monthly_spend`.
Fitted on the full data only to document the step. **In Week 3 it will be fitted on the training split only** to prevent data leakage.

## Final data quality check
| Check | Raw | Cleaned |
|---|---|---|
| Rows | 3530 | 3500 |
| Columns | 21 | 25 (cleaned) / 30 (preprocessed) |
| Missing values | yes | 0 |
| Duplicates | 30 | 0 |
| All features numeric | no | yes (preprocessed file) |
