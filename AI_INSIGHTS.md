# AI Insights Report

_Generated automatically from `eda_summary.json` (offline rule-based writer)._

## Executive summary
- Overall churn is **30.29%** across 3,500 customers.
- Contract type is the clearest driver: **45.1%** of month-to-month customers churn versus **5.4%** on two-year contracts.
- Churn is highest early in the lifecycle: the **0-12 month** group churns at **57.1%**.
- Fiber-optic customers churn at **39.8%** compared with **23.4%** for DSL; electronic-check payers churn at **36.8%**.
- The features that matter most across three importance methods are: Contract_Two year, tenure, TotalCharges, tenure_group_49-72.

## Customer segments
- **Highest risk** (1,537 customers): churn 44.4%, average tenure 20.6 months, 64.3% month-to-month, 62.1% fiber optic, average bill 82.0.
- **Lowest risk** (952 customers): churn 15.0%, average tenure 56.0 months.

## Model signal
- A baseline Random Forest reaches ROC-AUC **0.769**. The top 10% highest-risk customers churn at **68.6%** (lift **2.26x**), so a retention campaign can be aimed at a small, high-risk group.
- Accuracy (0.739) is only slightly above always guessing the majority class (0.697), so Precision, Recall and F1 must be used to judge models in Week 3.

## Data quality
- Overall quality score improved from **99.22%** to **100.0%** after cleaning.

## Suggested actions (hypotheses to test, not proven causes)
1. Offer incentives to move month-to-month customers to annual contracts.
2. Add an onboarding and check-in programme for customers in their first 12 months.
3. Review fiber-optic pricing and service quality, since this group churns much more than DSL.
4. Encourage automatic payment methods instead of electronic check.
5. Use the risk score to prioritise outreach to the highest-risk decile first.

## Caveat
This analysis uses a synthetic dataset built in the Telco schema, so the exact numbers illustrate the method and will differ on real data.
