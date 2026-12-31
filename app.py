from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, render_template

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Loan_Dataset.csv"

app = Flask(__name__)

if not DATA_FILE.exists():
    raise SystemExit(f"Dataset not found: put Loan_Dataset.csv next to app.py ({DATA_FILE})")

df = pd.read_csv(DATA_FILE)


def nums(values):
    """Series/list -> JSON-safe list (NaN becomes null)."""
    return [None if pd.isna(v) else round(float(v), 2) for v in values]


def points(frame, x, y):
    """Two columns -> [{x, y}] for scatter charts."""
    pts = frame[[x, y]].dropna()
    return [{"x": float(a), "y": float(b)} for a, b in zip(pts[x], pts[y])]


def band(series, bins, labels):
    return pd.cut(series, bins=bins, labels=labels, right=False)


AGE_BINS = [18, 25, 35, 45, 55, 65, 100]
AGE_LABELS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]




def build_data():
    d = df.copy()
    out = {}

    # KPI cards
    out["kpis"] = {
        "applications": int(len(d)),
        "approval_rate": round(float(d["Loan_Approval_Status"].mean() * 100), 1),
        "avg_loan": round(float(d["Loan_Amount_Requested"].mean()), 0),
        "avg_score": round(float(d["Credit_Score"].mean()), 0),
    }

    # 1. Annual income vs loan amount (sampled scatter)
    sample = d.sample(min(2000, len(d)), random_state=1)
    out["income_vs_loan"] = points(sample, "Annual_Income", "Loan_Amount_Requested")

    # 2. Average loan amount by credit score range
    score_labels = ["300-399", "400-499", "500-599", "600-699", "700-799", "800-850"]
    d["Score Range"] = band(d["Credit_Score"], [300, 400, 500, 600, 700, 800, 851], score_labels)
    avg = d.groupby("Score Range", observed=False)["Loan_Amount_Requested"].mean()
    out["loan_by_score"] = {"labels": score_labels, "values": nums(avg)}

    # 3. Loan purpose vs loan term (stacked)
    term_labels = ["1-5yrs", "5-10yrs", "10-15yrs", "15-20yrs"]
    d["Term_Band"] = band(d["Loan_Term"], [0, 60, 120, 180, 240], term_labels)
    cross = pd.crosstab(d["Loan_Purpose"], d["Term_Band"]).reindex(columns=term_labels, fill_value=0)
    cross = cross.loc[cross.sum(axis=1).sort_values(ascending=False).index]
    out["purpose_term"] = {
        "labels": [str(i) for i in cross.index],
        "series": {t: [int(v) for v in cross[t]] for t in term_labels},
    }

    # 4. Average credit score by age
    d["Age Group"] = band(d["Age"], AGE_BINS, AGE_LABELS)
    score_age = d.groupby("Age Group", observed=False)["Credit_Score"].mean()
    out["score_by_age"] = {"labels": AGE_LABELS, "values": nums(score_age)}

    # 5. Approval rate by age
    rate_age = d.groupby("Age Group", observed=False)["Loan_Approval_Status"].mean() * 100
    out["approval_by_age"] = {"labels": AGE_LABELS, "values": nums(rate_age)}

    # 6. Loan type vs loan purpose (horizontal)
    counts = pd.crosstab(d["Loan_Purpose"], d["Loan_Type"])
    out["type_purpose"] = {
        "labels": [str(i) for i in counts.index],
        "series": {str(c): [int(v) for v in counts[c]] for c in counts.columns},
    }

    # 7. Loan approval by gender (pie)
    d["Status"] = d["Loan_Approval_Status"].map({0: "Rejected", 1: "Approved"})
    g = pd.crosstab(d["Status"], d["Gender"]).reindex(["Approved", "Rejected"], fill_value=0)
    combo = g.stack()
    out["approval_gender"] = {
        "labels": [f"{gender} - {status}" for status, gender in combo.index],
        "values": [int(v) for v in combo],
    }

    # 8. Correlation heatmap
    c = d.copy()
    c["Gender"] = c["Gender"].map({"Male": 0, "Female": 1})
    c["Loan_Type"] = c["Loan_Type"].map({"Secured": 0, "Unsecured": 1})
    cols = ["Loan_Approval_Status", "Credit_Score", "Annual_Income",
            "Total_Existing_Loan_Amount", "Existing_Loans", "Monthly_Expenses",
            "Age", "Gender", "Loan_Type"]
    corr = c[cols].corr()
    out["correlation"] = {"labels": cols, "matrix": [nums(corr.iloc[i]) for i in range(len(cols))]}

    # 9. Occupation type (donut)
    occ = d["Occupation_Type"].value_counts()
    out["occupation"] = {"labels": [str(i) for i in occ.index], "values": [int(v) for v in occ]}

    # 10. Approval rate by credit score band
    band_labels = ["300-450", "451-550", "551-650", "651-750", "751-850"]
    bands = pd.cut(d["Credit_Score"], bins=[299, 450, 550, 650, 750, 850], labels=band_labels)
    rate_score = d.groupby(bands, observed=False)["Loan_Approval_Status"].mean() * 100
    out["approval_by_score"] = {"labels": band_labels, "values": nums(rate_score)}

    # 11. Average credit score by employment status and education
    pv = d.pivot_table(index="Employment_Status", columns="Education",
                       values="Credit_Score", aggfunc="mean")
    out["score_employment_education"] = {
        "labels": [str(i) for i in pv.index],
        "series": {str(col): nums(pv[col]) for col in pv.columns},
    }

    # 12. Credit score vs interest rate (sampled scatter)
    out["score_vs_rate"] = points(sample, "Credit_Score", "Interest_Rate")

    # 13. Loan amount requested by purpose (pie)
    total = d.groupby("Loan_Purpose")["Loan_Amount_Requested"].sum()
    out["amount_by_purpose"] = {"labels": [str(i) for i in total.index], "values": nums(total)}

    return out


DASHBOARD_DATA = build_data()




@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/data")
def api_data():
    return jsonify(DASHBOARD_DATA)


if __name__ == "__main__":
    app.run(debug=True)
