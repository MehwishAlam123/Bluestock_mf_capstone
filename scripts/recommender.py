"""Simple fund recommender: top funds by Sharpe ratio for a given risk appetite."""
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED = BASE_DIR / "data" / "processed"

RISK_MAP = {
    "Low": ["Low"],
    "Moderate": ["Moderate", "Moderately High"],
    "High": ["High", "Very High"],
}


def load_funds():
    """Join the fund master with our own Sharpe, return and drawdown results."""
    funds = pd.read_csv(PROCESSED / "clean_fund_master.csv")
    for file_name, column in [("sharpe_values.csv", "sharpe_ratio"),
                              ("cagr_report.csv", "cagr_3yr_pct"),
                              ("max_drawdown.csv", "max_drawdown_pct")]:
        extra = pd.read_csv(PROCESSED / file_name)[["amfi_code", column]]
        funds = funds.merge(extra, on="amfi_code")
    return funds


def candidates(risk_appetite, plan=None):
    """All funds that match the risk appetite (and the plan, if given)."""
    if risk_appetite not in RISK_MAP:
        raise ValueError("risk_appetite must be one of: " + ", ".join(RISK_MAP))
    funds = load_funds()
    funds = funds[funds["risk_category"].isin(RISK_MAP[risk_appetite])]
    if plan:
        funds = funds[funds["plan"].str.lower() == plan.lower()]
    return funds


def recommend(risk_appetite, plan=None, top_n=3):
    """Return the top_n matching funds, ranked by Sharpe ratio."""
    funds = candidates(risk_appetite, plan)
    top = funds.sort_values("sharpe_ratio", ascending=False).head(top_n)
    columns = ["scheme_name", "sub_category", "plan", "risk_category",
               "sharpe_ratio", "cagr_3yr_pct", "max_drawdown_pct", "expense_ratio_pct"]
    return top[columns].round(2).reset_index(drop=True)


if __name__ == "__main__":
    level = sys.argv[1] if len(sys.argv) > 1 else "Moderate"
    plan = sys.argv[2] if len(sys.argv) > 2 else None
    table = recommend(level, plan)
    print("Risk appetite:", level, "| plan:", plan or "any",
          "| funds to choose from:", len(candidates(level, plan)))
    print(table.to_string(index=False))
    if (table["sharpe_ratio"] < 0).any():
        print("Note: a negative Sharpe means the fund earned less than the 6.5% safe rate.")
    print("Educational project, not financial advice.")
