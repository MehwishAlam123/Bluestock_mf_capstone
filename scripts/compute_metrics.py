"""Compute performance and risk metrics from the cleaned NAV data."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED = BASE_DIR / "data" / "processed"

RF = 0.065
TRADING_DAYS = 252
BENCHMARK = "NIFTY100"


def load_inputs():
    """Read the cleaned files that etl_pipeline.py creates."""
    for name in ["clean_nav.csv", "clean_fund_master.csv", "clean_benchmark_indices.csv"]:
        if not (PROCESSED / name).exists():
            raise FileNotFoundError("Missing " + name + ". Run etl_pipeline.py first.")
    nav = pd.read_csv(PROCESSED / "clean_nav.csv", parse_dates=["date"])
    master = pd.read_csv(PROCESSED / "clean_fund_master.csv")
    bench = pd.read_csv(PROCESSED / "clean_benchmark_indices.csv", parse_dates=["date"])
    nav = nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
    return nav, master, bench


def returns_and_cagr(nav):
    """Total, annualised and 1-year return, 3-year CAGR and volatility per fund."""
    rows = []
    for code, g in nav.groupby("amfi_code"):
        n = len(g) - 1
        start, end = g["nav"].iloc[0], g["nav"].iloc[-1]
        ratio = end / start
        rows.append({
            "amfi_code": code,
            "trading_days": n,
            "total_return_pct": (ratio - 1) * 100,
            "annualised_return_pct": (ratio ** (TRADING_DAYS / n) - 1) * 100,
            "annualised_volatility_pct": g["daily_return"].std() * np.sqrt(TRADING_DAYS) * 100,
            "return_1yr_pct": (end / g["nav"].iloc[-1 - TRADING_DAYS] - 1) * 100,
            "cagr_3yr_pct": ((end / g["nav"].iloc[-1 - 3 * TRADING_DAYS]) ** (1 / 3) - 1) * 100,
        })
    out = pd.DataFrame(rows)
    numbers = [c for c in out.columns if c not in ("amfi_code", "trading_days")]
    out[numbers] = out[numbers].round(4)
    return out


def sharpe_sortino(nav):
    """Sharpe uses all the wobble; Sortino uses only days below the safe rate."""
    work = nav.copy()
    work["excess"] = work["daily_return"] - RF / TRADING_DAYS
    work["shortfall_sq"] = np.minimum(work["excess"], 0) ** 2
    by_fund = work.groupby("amfi_code")
    sharpe = by_fund["excess"].mean() / by_fund["daily_return"].std() * np.sqrt(TRADING_DAYS)
    downside = np.sqrt(by_fund["shortfall_sq"].mean())
    sortino = by_fund["excess"].mean() / downside * np.sqrt(TRADING_DAYS)
    out = pd.DataFrame({"sharpe_ratio": sharpe.round(3), "sortino_ratio": sortino.round(3)})
    return out.reset_index()


def alpha_beta(nav, bench):
    """Regress each fund's daily returns on the Nifty 100's daily returns."""
    index = (bench[bench["index_name"] == BENCHMARK]
             .sort_values("date").set_index("date")["close_value"])
    market = index.pct_change().rename("market_return")
    rows = []
    for code, g in nav.groupby("amfi_code"):
        pair = g.set_index("date")["daily_return"].to_frame("fund_return").join(market).dropna()
        fit = stats.linregress(pair["market_return"], pair["fund_return"])
        rows.append({"amfi_code": code, "beta": fit.slope,
                     "alpha_pct": fit.intercept * TRADING_DAYS * 100,
                     "r_squared": fit.rvalue ** 2, "p_value": fit.pvalue})
    out = pd.DataFrame(rows)
    out[["beta", "alpha_pct", "r_squared"]] = out[["beta", "alpha_pct", "r_squared"]].round(4)
    return out


def drawdowns(nav):
    """Worst peak-to-trough fall of each fund, with peak, trough and recovery dates."""
    work = nav.copy()
    work["running_max"] = work.groupby("amfi_code")["nav"].cummax()
    work["drawdown"] = work["nav"] / work["running_max"] - 1
    rows = []
    for code, g in work.groupby("amfi_code"):
        g = g.reset_index(drop=True)
        trough = g["drawdown"].idxmin()
        peak_nav = g.loc[trough, "running_max"]
        before = g.loc[:trough]
        peak = before.index[before["nav"] == peak_nav][0]
        after = g.loc[trough:]
        recovered = after[after["nav"] >= peak_nav]
        rows.append({
            "amfi_code": code,
            "max_drawdown_pct": round(g.loc[trough, "drawdown"] * 100, 2),
            "peak_date": g.loc[peak, "date"].date(),
            "trough_date": g.loc[trough, "date"].date(),
            "recovery_date": recovered["date"].iloc[0].date() if len(recovered) else "not recovered",
            "trading_days_peak_to_trough": trough - peak,
        })
    return pd.DataFrame(rows)


def var_cvar(nav):
    """Historical Value at Risk and Conditional VaR at 95 percent."""
    rows = []
    for code, g in nav.groupby("amfi_code"):
        r = g["daily_return"].dropna()
        var95 = np.percentile(r, 5)
        rows.append({"amfi_code": code,
                     "var_95_pct": round(var95 * 100, 3),
                     "cvar_95_pct": round(r[r <= var95].mean() * 100, 3),
                     "worst_day_pct": round(r.min() * 100, 3),
                     "days": len(r)})
    return pd.DataFrame(rows)


def scorecard(master, returns, ratios, ab, dd):
    """Score out of 100: 30% return, 25% Sharpe, 20% Alpha, 15% cheap fees, 10% small drawdown."""
    card = master[["amfi_code", "scheme_name", "category", "sub_category", "plan",
                   "expense_ratio_pct"]].rename(columns={"category": "asset_class"})
    card = (card.merge(returns[["amfi_code", "cagr_3yr_pct"]], on="amfi_code")
                .merge(ratios[["amfi_code", "sharpe_ratio"]], on="amfi_code")
                .merge(ab[["amfi_code", "alpha_pct"]], on="amfi_code")
                .merge(dd[["amfi_code", "max_drawdown_pct"]], on="amfi_code"))
    card["rank_return"] = card["cagr_3yr_pct"].rank(pct=True) * 100
    card["rank_sharpe"] = card["sharpe_ratio"].rank(pct=True) * 100
    card["rank_alpha"] = card["alpha_pct"].rank(pct=True) * 100
    card["rank_expense"] = card["expense_ratio_pct"].rank(pct=True, ascending=False) * 100
    card["rank_drawdown"] = card["max_drawdown_pct"].rank(pct=True) * 100
    card["score"] = (0.30 * card["rank_return"] + 0.25 * card["rank_sharpe"]
                     + 0.20 * card["rank_alpha"] + 0.15 * card["rank_expense"]
                     + 0.10 * card["rank_drawdown"]).round(1)
    card["overall_rank"] = card["score"].rank(ascending=False, method="min").astype(int)
    card["rank_in_asset_class"] = (card.groupby("asset_class")["score"]
                                   .rank(ascending=False, method="min").astype(int))
    return card.sort_values("score", ascending=False)


def save(table, name):
    """Save a CSV and report how much it differs from the previous version."""
    path = PROCESSED / name
    note = "new file"
    if path.exists():
        old = pd.read_csv(path)
        if list(old.columns) == list(table.columns) and len(old) == len(table):
            numbers = table.select_dtypes("number").columns
            a = old.sort_values("amfi_code").reset_index(drop=True)[numbers].astype(float).to_numpy()
            b = table.sort_values("amfi_code").reset_index(drop=True)[numbers].astype(float).to_numpy()
            note = "max difference from previous file: " + str(float(np.nanmax(np.abs(a - b))))
        else:
            note = "columns or rows differ from the previous file"
    table.to_csv(path, index=False)
    print("  saved", name.ljust(26), table.shape, "|", note)


def main():
    try:
        nav, master, bench = load_inputs()
    except FileNotFoundError as error:
        print("Metrics stopped:", error)
        sys.exit(1)

    names = master[["amfi_code", "scheme_name"]]
    returns = returns_and_cagr(nav)
    ratios = sharpe_sortino(nav)
    ab = alpha_beta(nav, bench)
    dd = drawdowns(nav)
    var = var_cvar(nav)
    card = scorecard(master, returns, ratios, ab, dd)

    print("Saving metric files...")
    named = returns.merge(names, on="amfi_code")
    save(named[["amfi_code", "scheme_name", "trading_days", "total_return_pct",
                "annualised_return_pct", "annualised_volatility_pct"]], "returns_computed.csv")
    save(named[["amfi_code", "scheme_name", "return_1yr_pct", "cagr_3yr_pct"]], "cagr_report.csv")
    save(ratios.merge(names, on="amfi_code")[["amfi_code", "scheme_name", "sharpe_ratio"]], "sharpe_values.csv")
    save(ratios.merge(names, on="amfi_code")[["amfi_code", "scheme_name", "sortino_ratio"]], "sortino_values.csv")
    save(ab.merge(names, on="amfi_code")[["amfi_code", "scheme_name", "beta", "alpha_pct",
                                          "r_squared", "p_value"]], "alpha_beta.csv")
    save(dd.merge(names, on="amfi_code")[["amfi_code", "scheme_name", "max_drawdown_pct", "peak_date",
                                          "trough_date", "recovery_date",
                                          "trading_days_peak_to_trough"]], "max_drawdown.csv")
    save(var.merge(names, on="amfi_code")[["amfi_code", "scheme_name", "var_95_pct", "cvar_95_pct",
                                           "worst_day_pct", "days"]], "var_cvar_report.csv")
    save(card.round(2), "fund_scorecard.csv")

    best = ratios.merge(names, on="amfi_code").sort_values("sharpe_ratio", ascending=False).iloc[0]
    top = card.iloc[0]
    print("Best Sharpe:", best["scheme_name"], best["sharpe_ratio"])
    print("Scorecard rank 1:", top["scheme_name"], top["score"])
    print("Metrics finished.")


if __name__ == "__main__":
    main()
