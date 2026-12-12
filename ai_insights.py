"""
AI insight generator for the Week 2 churn analysis.

Reads eda_summary.json (written by the notebook) and produces AI_INSIGHTS.md, an executive
summary with recommended actions.

Two modes:
  python ai_insights.py          offline rule-based writer (no internet, no API key needed)
  python ai_insights.py --llm    asks an LLM (Groq, OpenAI-compatible API) to write the report
                                 from the same numbers; needs the GROQ_API_KEY environment variable.
                                 Optional: GROQ_MODEL to choose the model.
If the LLM call fails for any reason the script falls back to the offline writer.
The LLM is only given the aggregated numbers (no customer rows) and is told to use nothing else.
"""
import json
import os
import sys
import urllib.request

SUMMARY_FILE = "eda_summary.json"
OUT_FILE = "AI_INSIGHTS.md"


def load_summary():
    with open(SUMMARY_FILE) as f:
        s = json.load(f)
    s.pop("cube", None)  # raw group table is not needed for the narrative
    return s


def rule_based_report(s):
    cb = s["churn_by"]; m = s["model"]; dq = s["data_quality"]; seg = s["segments"]
    top = ", ".join(f["feature"] for f in s["top_features"][:4])
    hi, lo = seg[0], seg[-1]
    worst_tenure = max(cb["tenure_group"], key=cb["tenure_group"].get)
    lines = [
        "# AI Insights Report", "",
        "_Generated automatically from `eda_summary.json` (offline rule-based writer)._", "",
        "## Executive summary",
        f"- Overall churn is **{s['churn_rate']}%** across {s['dataset']['clean_rows']:,} customers.",
        f"- Contract type is the clearest driver: **{cb['Contract']['Month-to-month']}%** of month-to-month customers churn versus "
        f"**{cb['Contract']['Two year']}%** on two-year contracts.",
        f"- Churn is highest early in the lifecycle: the **{worst_tenure} month** group churns at **{cb['tenure_group'][worst_tenure]}%**.",
        f"- Fiber-optic customers churn at **{cb['InternetService']['Fiber optic']}%** compared with **{cb['InternetService']['DSL']}%** for DSL; "
        f"electronic-check payers churn at **{cb['PaymentMethod']['Electronic check']}%**.",
        f"- The features that matter most across three importance methods are: {top}.", "",
        "## Customer segments",
        f"- **{hi['segment']}** ({hi['customers']:,} customers): churn {hi['churn_%']}%, average tenure {hi['avg_tenure']} months, "
        f"{hi['month_to_month_%']}% month-to-month, {hi['fiber_%']}% fiber optic, average bill {hi['avg_monthly']}.",
        f"- **{lo['segment']}** ({lo['customers']:,} customers): churn {lo['churn_%']}%, average tenure {lo['avg_tenure']} months.", "",
        "## Model signal",
        f"- A baseline Random Forest reaches ROC-AUC **{m['auc']}**. The top 10% highest-risk customers churn at **{m['top_decile_churn']}%** "
        f"(lift **{m['top_decile_lift']}x**), so a retention campaign can be aimed at a small, high-risk group.",
        f"- Accuracy ({m['accuracy']}) is only slightly above always guessing the majority class ({m['majority_baseline']}), "
        "so Precision, Recall and F1 must be used to judge models in Week 3.", "",
        "## Data quality",
        f"- Overall quality score improved from **{dq['raw']['Overall']}%** to **{dq['cleaned']['Overall']}%** after cleaning.", "",
        "## Suggested actions (hypotheses to test, not proven causes)",
        "1. Offer incentives to move month-to-month customers to annual contracts.",
        "2. Add an onboarding and check-in programme for customers in their first 12 months.",
        "3. Review fiber-optic pricing and service quality, since this group churns much more than DSL.",
        "4. Encourage automatic payment methods instead of electronic check.",
        "5. Use the risk score to prioritise outreach to the highest-risk decile first.", "",
        "## Caveat",
        "This analysis uses a synthetic dataset built in the Telco schema, so the exact numbers illustrate the method and will differ on real data.", "",
    ]
    return "\n".join(lines)


def llm_report(s):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set")
    prompt = ("You are a data analyst. Write a concise executive report (markdown, under 350 words) with sections: "
              "Executive summary, Segments, Model signal, Suggested actions, Caveat. Use ONLY the numbers in the JSON below, "
              "do not invent any figure, and describe suggested actions as hypotheses.\n\n" + json.dumps(s))
    body = json.dumps({"model": os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile"),
                       "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}).encode()
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = json.loads(r.read())["choices"][0]["message"]["content"]
    return "# AI Insights Report\n\n_Written by an LLM from `eda_summary.json` (aggregated numbers only)._\n\n" + text


if __name__ == "__main__":
    summary = load_summary()
    report = None
    if "--llm" in sys.argv:
        try:
            report = llm_report(summary)
            print("LLM report generated")
        except Exception as e:
            print("LLM mode failed, using offline writer:", e)
    report = report or rule_based_report(summary)
    with open(OUT_FILE, "w") as f:
        f.write(report)
    print("Saved", OUT_FILE)
