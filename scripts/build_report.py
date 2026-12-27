"""Build reports/Final_Report.pdf from the files created by the pipeline and the notebooks."""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

BASE = Path(__file__).resolve().parent.parent
PROC = BASE / "data" / "processed"
CHARTS = BASE / "reports" / "charts"
DASH = BASE / "dashboard"
OUT = BASE / "reports" / "Final_Report.pdf"
sys.path.insert(0, str(BASE / "scripts"))

NAVY = colors.HexColor("#1F3A5F")
TEAL = colors.HexColor("#2A7F8E")
LIGHT = colors.HexColor("#EEF3F8")
NOTES = []

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10,
                      leading=14.5, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=8.8, leading=12, spaceAfter=0)
caption = ParagraphStyle("caption", parent=small, textColor=colors.HexColor("#444444"),
                         spaceBefore=3, spaceAfter=10)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16,
                    leading=20, textColor=NAVY, spaceBefore=6, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12,
                    leading=16, textColor=TEAL, spaceBefore=10, spaceAfter=4)
title = ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=26,
                       leading=32, textColor=NAVY, alignment=0, spaceAfter=6)
subtitle = ParagraphStyle("subtitle", parent=body, fontSize=13, leading=18, textColor=TEAL)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=2, spaceAfter=3)


def P(text, style=body):
    return Paragraph(text, style)


def bullets(items):
    return [Paragraph(t, bullet, bulletText="\u2022") for t in items]


def num(value, digits=1):
    return format(value, ",." + str(digits) + "f")


def table(rows, widths, header=True):
    data = []
    for r_i, row in enumerate(rows):
        head = header and r_i == 0
        style = ParagraphStyle("c", parent=small, textColor=colors.white if head else colors.black)
        data.append([Paragraph(("<b>%s</b>" % c) if head else str(c), style) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5CED8")),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    for i in range(2, len(rows), 2):
        style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return [t, Spacer(1, 8)]


def df_table(df, widths):
    rows = [list(df.columns)] + df.astype(str).values.tolist()
    return table(rows, widths)


def figure(path, text, width=15.5 * cm):
    """A picture with a caption; a short note if the picture file is missing."""
    path = Path(path)
    if not path.exists():
        NOTES.append("missing picture: " + path.name)
        return [P("(Picture not found: " + path.name + ")", small)]
    w, h = ImageReader(str(path)).getSize()
    return [KeepTogether([Image(str(path), width=width, height=width * h / w), P(text, caption)])]


def load(name):
    path = PROC / name
    if not path.exists():
        raise FileNotFoundError(name + " is missing in data/processed")
    return pd.read_csv(path)


def short(names):
    return names.str.replace(" - .*", "", regex=True)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(2 * cm, 1.2 * cm, "Bluestock Mutual Fund Analytics Platform | Final Report | Mehwish")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, "Page %d" % doc.page)
    canvas.restoreState()


# ---------------------------------------------------------------- sections
def cover():
    story = [Spacer(1, 3 * cm), P("Bluestock Fintech", subtitle),
             P("Mutual Fund Analytics Platform", title),
             P("Final Capstone Report", subtitle), Spacer(1, 0.8 * cm)]
    story += table([
        ["Prepared by", "Mehwish"],
        ["Company", "Bluestock Fintech Pvt. Ltd."],
        ["Project", "Mutual Fund Analytics Capstone (individual project)"],
        ["Report date", time.strftime("%B %Y")],
        ["Repository", "github.com/MehwishAlam123/Bluestock_mf_capstone"],
        ["Tools", "Python, pandas, SQLite, SQL, Power BI, Git"],
    ], [4 * cm, 12.6 * cm], header=False)
    story += [Spacer(1, 1 * cm),
              P("Educational project based on public data (AMFI India, mfapi.in, NSE and BSE). "
                "Parts of the datasets are simulated. Nothing in this report is financial advice. "
                "Mutual fund investments are subject to market risks.", small), PageBreak()]
    return story


def executive_summary():
    sip = load("clean_sip_inflows.csv").sort_values("month")
    folio = load("clean_folio_count.csv").sort_values("month")
    aum = load("clean_aum.csv")
    card = load("fund_scorecard.csv")
    sharpe = load("sharpe_values.csv")
    dd = load("max_drawdown.csv")
    latest = aum[aum["date"] == aum["date"].max()].sort_values("aum_lakh_crore", ascending=False)
    top = card.sort_values("score", ascending=False).iloc[0]
    worst = dd.sort_values("max_drawdown_pct").iloc[0]
    first, last = sip["sip_inflow_crore"].iloc[0], sip["sip_inflow_crore"].iloc[-1]
    story = [P("1. Executive summary", h1),
             P("This project built an analytics platform for mutual fund data: a pipeline that cleans "
               "ten datasets and loads them into a SQLite database, a set of performance and risk "
               "measures calculated from daily NAV history, and a four-page Power BI dashboard. "
               "The main results are below.", body)]
    story += bullets([
        "<b>Pipeline.</b> One command (<font face='Courier'>python scripts/run_pipeline.py</font>) "
        "rebuilds the clean files, the 10-table database and every metric.",
        "<b>Industry growth.</b> Monthly SIP inflow rose from Rs. %s crore to Rs. %s crore (%sx). "
        "Folios grew from %s to %s crore." % (num(first, 0), num(last, 0), num(last / first, 2),
                                                num(folio["total_folios_crore"].iloc[0], 2),
                                                num(folio["total_folios_crore"].iloc[-1], 2)),
        "<b>Fund houses.</b> %s is the largest (Rs. %s lakh crore), followed by %s and %s." % (
            latest["fund_house"].iloc[0], num(latest["aum_lakh_crore"].iloc[0], 2),
            latest["fund_house"].iloc[1], latest["fund_house"].iloc[2]),
        "<b>Scorecard.</b> The highest-scoring fund is %s (score %s out of 100)." % (
            top["scheme_name"], num(top["score"], 1)),
        "<b>Risk.</b> %d of %d funds had a negative Sharpe ratio (they earned less than the 6.5%% "
        "safe rate). The deepest fall was %s%% (%s)." % (
            int((sharpe["sharpe_ratio"] < 0).sum()), len(sharpe), num(worst["max_drawdown_pct"], 1),
            worst["scheme_name"]),
        "<b>Main limitation.</b> The fund price series in the provided data are simulated "
        "independently, so funds, and the indices, do not move together. Beta, Alpha and tracking "
        "error therefore cannot be read as real market behaviour (sections 5 and 9).",
    ])
    return story


def data_section():
    files = [
        ("01_fund_master.csv", "clean_fund_master.csv", "Master list of the 40 schemes"),
        ("02_nav_history.csv", "clean_nav.csv", "Daily NAV, Jan 2022 to May 2026"),
        ("03_aum_by_fund_house.csv", "clean_aum.csv", "AUM of 10 fund houses at 9 dates"),
        ("04_monthly_sip_inflows.csv", "clean_sip_inflows.csv", "Monthly SIP inflow, Jan 2022 to Dec 2025"),
        ("05_category_inflows.csv", "clean_category_inflows.csv", "Net inflow by category, FY 2024-25"),
        ("06_industry_folio_count.csv", "clean_folio_count.csv", "Industry folio milestones"),
        ("07_scheme_performance.csv", "clean_performance.csv", "Provided performance figures"),
        ("08_investor_transactions.csv", "clean_transactions.csv", "5,000 investors, SIP / Lumpsum / Redemption"),
        ("09_portfolio_holdings.csv", "clean_portfolio_holdings.csv", "Stock holdings of equity funds"),
        ("10_benchmark_indices.csv", "clean_benchmark_indices.csv", "Daily closing values of 7 indices"),
    ]
    rows = [["Raw file", "Content", "Rows"]]
    for raw, clean, text in files:
        rows.append([raw, text, num(len(load(clean)), 0)])
    story = [P("2. Data and sources", h1),
             P("All data comes from the ten CSV files provided with the project, based on AMFI India, "
               "mfapi.in, NSE and BSE public information. Part of the data is real (AMFI figures for "
               "AUM, SIP inflow and folios) and part is simulated (NAV paths and investor transactions), "
               "as the project brief states.", body)]
    story += table(rows, [5.6 * cm, 8.6 * cm, 2.4 * cm])
    story += [P("Six live NAV histories were also downloaded from the mfapi.in API "
                "(<font face='Courier'>live_nav_fetch.py</font>). The scheme codes printed in the "
                "project brief returned the wrong funds for five of the six schemes, so the correct "
                "codes were found with the API's search endpoint. Several Bluechip and Top 100 funds "
                "have been renamed Large Cap funds, which is why searching by the old names failed.", body)]
    return story


def etl_section():
    story = [P("3. Architecture, ETL and database", h1),
             P("The pipeline follows Extract, Transform, Load, Analyse, Visualise:", body)]
    story += bullets([
        "<b>Extract:</b> ten provided CSV files plus live NAV from mfapi.in.",
        "<b>Transform</b> (<font face='Courier'>etl_pipeline.py</font>): text is trimmed, dates become "
        "real dates, NAV rows are sorted and checked (no duplicates, NAV above 0), transactions are "
        "validated (amount above 0, known type, known fund code), and daily returns are added.",
        "<b>Load:</b> a SQLite database with 1 dimension table (<font face='Courier'>dim_fund</font>) "
        "and 9 fact tables, with primary keys, foreign keys on <font face='Courier'>amfi_code</font>, "
        "check rules and 6 indexes. The schema is in <font face='Courier'>sql/schema.sql</font>.",
        "<b>Analyse</b> (<font face='Courier'>compute_metrics.py</font>): returns, CAGR, Sharpe, Sortino, "
        "Alpha, Beta, maximum drawdown, VaR, CVaR and the fund scorecard.",
        "<b>Visualise:</b> Power BI dashboard connected to the cleaned CSV files.",
    ])
    story += [P("Data quality findings", h2)]
    story += table([
        ["Check", "Result"],
        ["Missing values", "9 of 10 files had none. 04_monthly_sip_inflows had 12 empty cells in "
                           "yoy_growth_pct, expected because 2022 has no earlier year to compare with. "
                           "They were left empty, not filled."],
        ["Duplicate rows", "None in any file."],
        ["Fund codes", "All 40 codes in the master list exist in the NAV file, and the reverse. "
                       "Every transaction points to a known fund. Database foreign key check: no broken links."],
        ["NAV history", "1,150 weekdays per fund, no weekend rows and no gaps, so no forward-fill was needed."],
        ["Transactions", "No invalid amounts or types. The dates run from 1 Jan 2024 to 30 May 2025."],
        ["Fund master", "34 Equity and 6 Debt funds, no Hybrid funds, 32 Regular and 8 Direct plans, "
                        "and five risk levels (the brief lists four)."],
    ], [3.6 * cm, 13 * cm])
    story += [P("Ten analytical SQL queries (top funds by AUM, monthly average NAV, SIP growth, "
                "transactions by state and others) are saved in <font face='Courier'>sql/queries.sql</font>, "
                "and every column is described in <font face='Courier'>data_dictionary.md</font>.", body)]
    return story


def eda_section():
    nav = load("clean_nav.csv")
    master = load("clean_fund_master.csv")
    sip = load("clean_sip_inflows.csv").sort_values("month")
    folio = load("clean_folio_count.csv").sort_values("month")
    cat = load("clean_category_inflows.csv")
    tx = load("clean_transactions.csv")
    nav["rebased"] = nav["nav"] / nav.groupby("amfi_code")["nav"].transform("first") * 100
    end = nav.groupby("amfi_code")["rebased"].last().rename("end").reset_index().merge(
        master[["amfi_code", "scheme_name", "category"]], on="amfi_code")
    equity, debt = end[end["category"] == "Equity"], end[end["category"] == "Debt"]
    returns = nav.pivot(index="date", columns="amfi_code", values="daily_return_pct")
    corr = returns.corr().values[~np.eye(returns.shape[1], dtype=bool)]
    cat_total = cat.groupby("category")["net_inflow_crore"].sum().sort_values(ascending=False)
    sip_tx = tx[tx["transaction_type"] == "SIP"]
    tier = sip_tx.groupby("city_tier")["amount_inr"].sum()
    age = sip_tx.groupby("age_group")["amount_inr"].mean()
    peak = sip.loc[sip["yoy_growth_pct"].idxmax()]

    story = [P("4. Exploratory data analysis", h1),
             P("Fifteen charts were drawn in the EDA notebook (all saved in <font face='Courier'>"
               "reports/charts</font>). The main ones are shown here with what they say.", body)]
    story += figure(CHARTS / "01_nav_trend_all_funds.png",
                    "Figure 1. NAV of all 40 funds, rebased to 100 on the first day.")
    story += bullets([
        "Equity funds ended between %s and %s (start = 100), a very wide spread. Debt funds ended between "
        "%s and %s, on smooth paths." % (num(equity["end"].min(), 0), num(equity["end"].max(), 0),
                                         num(debt["end"].min(), 0), num(debt["end"].max(), 0)),
        "Funds do not move together. The correlation between the daily returns of different funds "
        "averages %s (range %s to %s), even for two funds that copy the same Nifty 50 index. Real funds "
        "would show strong positive correlation, so the price series are independent simulations." % (
            num(corr.mean(), 2), num(corr.min(), 2), num(corr.max(), 2)),
    ])
    story += figure(CHARTS / "02_nav_trend_by_subcategory.png",
                    "Figure 2. Average growth by sub-category: more risk went with more growth.", 14 * cm)
    story += figure(CHARTS / "03_aum_by_fund_house.png",
                    "Figure 3. AUM by fund house (latest snapshot in each year).", 14 * cm)
    story += [P("Every fund house grew every year and the top three never changed. The AUM file has "
                "uneven snapshot dates (Sep 2022, Sep 2023, Dec 2024, Dec 2025), so the gaps between "
                "year bars are not all twelve months.", body)]
    story += figure(CHARTS / "04_sip_inflow_trend.png",
                    "Figure 4. Monthly SIP inflow, January 2022 to December 2025.", 14 * cm)
    story += [P("SIP inflow grew %sx. Year-on-year growth peaked at %s%% (%s) and has slowed since, "
                "although inflows kept rising: a growing base makes the same rupee increase a smaller "
                "percentage." % (num(sip["sip_inflow_crore"].iloc[-1] / sip["sip_inflow_crore"].iloc[0], 2),
                                 num(peak["yoy_growth_pct"], 1), peak["month"]), body)]
    story += figure(CHARTS / "12_folio_count_growth.png",
                    "Figure 5. Industry folios by type (crore).", 13.5 * cm)
    story += [P("Total folios grew from %s to %s crore (%sx); equity accounts for %s%% of the latest total." % (
        num(folio["total_folios_crore"].iloc[0], 2), num(folio["total_folios_crore"].iloc[-1], 2),
        num(folio["total_folios_crore"].iloc[-1] / folio["total_folios_crore"].iloc[0], 2),
        num(folio["equity_folios_crore"].iloc[-1] / folio["total_folios_crore"].iloc[-1] * 100, 0)), body)]
    story += figure(CHARTS / "07_category_heatmap_without_liquid.png",
                    "Figure 6. Net inflow by category and month, FY 2024-25 (Liquid excluded).", 14 * cm)
    story += [P("%s funds took in Rs. %s crore in the year, %sx the next category (%s). No category "
                "had a negative month." % (cat_total.index[0], num(cat_total.iloc[0], 0),
                                           num(cat_total.iloc[0] / cat_total.iloc[1], 1), cat_total.index[1]), body)]
    story += figure(CHARTS / "10_sip_amount_by_state.png",
                    "Figure 7. Total SIP amount by state.", 11 * cm)
    story += [P("Investor behaviour: T30 cities hold %s%% of SIP money. The average SIP is almost the same "
                "in every age group (Rs. %s to Rs. %s), so age changes how many investors there are, "
                "not how much each one invests." % (num(tier.get("T30", 0) / tier.sum() * 100, 1),
                                                    num(age.min(), 0), num(age.max(), 0)), body)]
    story += figure(CHARTS / "14_sector_allocation_donut.png",
                    "Figure 8. Sector split of the holdings of the equity funds.", 9.5 * cm)
    return story


def performance_section():
    card = load("fund_scorecard.csv").sort_values("score", ascending=False)
    dd = load("max_drawdown.csv")
    ab = load("alpha_beta.csv")
    sharpe = load("sharpe_values.csv")
    comp = load("comparison_with_provided.csv")
    te = load("tracking_error.csv")
    story = [P("5. Performance and risk analysis", h1),
             P("All measures were calculated from the daily NAV history: annualised return and "
               "volatility (252 trading days), 1-year return and 3-year CAGR, Sharpe and Sortino ratios "
               "(safe rate 6.5%), Alpha and Beta against the Nifty 100, maximum drawdown, and a scorecard "
               "out of 100 (30% 3-year return, 25% Sharpe, 20% Alpha, 15% low expense ratio, "
               "10% small drawdown, each measure ranked across the 40 funds). A 5-year CAGR cannot be "
               "calculated because the history covers only 4.6 years.", body)]
    cols = ["overall_rank", "scheme_name", "sub_category", "score", "cagr_3yr_pct", "sharpe_ratio",
            "max_drawdown_pct"]
    names = ["Rank", "Fund", "Sub-category", "Score", "3-yr CAGR %", "Sharpe", "Max drawdown %"]
    for label, part in [("Top 5 funds by score", card.head(5)), ("Bottom 5 funds by score", card.tail(5))]:
        view = part[cols].copy()
        view["scheme_name"] = short(view["scheme_name"])
        view.columns = names
        story += [P(label, h2)] + df_table(view.round(2), [1.2 * cm, 4.8 * cm, 2.6 * cm, 1.5 * cm,
                                                           2.1 * cm, 1.7 * cm, 2.7 * cm])
    worst = dd.sort_values("max_drawdown_pct").head(3)
    not_back = int((dd["recovery_date"] == "not recovered").sum())
    story += bullets([
        "%d of %d funds have a negative Sharpe ratio. All debt groups (Liquid, Gilt, Short Duration) "
        "were below the 6.5%% safe rate in this data." % (int((sharpe["sharpe_ratio"] < 0).sum()), len(sharpe)),
        "Deepest falls: " + "; ".join("%s (%s%%)" % (n, num(v, 1)) for n, v in zip(
            short(worst["scheme_name"]), worst["max_drawdown_pct"])) + ". %d funds had not regained "
        "their old peak when the data ends." % not_back,
        "The scorecard counts return twice, because Alpha here is almost the same as a fund's own "
        "return (correlation of the two ranks %s)." % num(card["rank_alpha"].corr(card["rank_return"]), 2),
    ])
    story += [P("Alpha, Beta and the provided figures", h2),
              P("Beta ranges from %s to %s (average %s) and R-squared averages %s, so the Nifty 100 explains "
                "almost none of any fund's daily moves; %d of %d funds have a statistically significant "
                "link (p below 0.05). Alpha is therefore just each fund's own average return and "
                "does not measure skill." % (num(ab["beta"].min(), 2), num(ab["beta"].max(), 2),
                                             num(ab["beta"].mean(), 2), num(ab["r_squared"].mean(), 4),
                                             int((ab["p_value"] < 0.05).sum()), len(ab)), body),
              P("Our results were compared with the provided file 07_scheme_performance.csv:", body)]
    comp = comp.rename(columns={"measure": "Measure", "our_average": "Our average",
                                "provided_average": "Provided average", "correlation": "Correlation",
                                "rank_correlation": "Rank correlation"})
    story += df_table(comp.round(2), [4 * cm, 3 * cm, 3.4 * cm, 3 * cm, 3.2 * cm])
    story += [P("The correlations are low, so the provided figures cannot be reproduced from the NAV "
                "history. All results in this report use our own calculations.", body)]
    story += figure(CHARTS / "benchmark_chart.png",
                    "Figure 9. Top 5 funds by scorecard against the Nifty 50 and Nifty 100 (last 3 years, start = 100).")
    grid = te.pivot(index="scheme", columns="benchmark", values="tracking_error_pct").round(1).reset_index()
    grid.columns = ["Fund"] + ["Tracking error vs " + c + " (%)" for c in grid.columns[1:]]
    story += df_table(grid, [7 * cm, 4.8 * cm, 4.8 * cm])
    story += [P("Tracking error is %s%% to %s%% for every fund, including two Nifty 50 index funds, whose "
                "tracking error would normally be below 1%%. The Nifty 50 and Nifty 100 also moved in "
                "opposite directions over the period, again showing that the series are independent." % (
                    num(te["tracking_error_pct"].min(), 0), num(te["tracking_error_pct"].max(), 0)), body)]
    return story


def advanced_section():
    var = load("var_cvar_report.csv").sort_values("var_95_pct")
    cohort = load("cohort_analysis.csv")
    pref = load("cohort_fund_preference.csv")
    sip = load("sip_continuity.csv")
    hhi = load("sector_hhi.csv").sort_values("hhi", ascending=False)
    story = [P("6. Advanced analytics", h1), P("Value at Risk", h2),
             P("Historical VaR at 95%% is the 5th percentile of a fund's daily returns, and CVaR is the "
               "average of the days at or below it. VaR ranges from %s%% to %s%% a day. CVaR is at or "
               "below VaR for every fund: %s." % (
                   num(var["var_95_pct"].min(), 2), num(var["var_95_pct"].max(), 2),
                   "yes" if (var["cvar_95_pct"] <= var["var_95_pct"]).all() else "no (please check)"), body)]
    view = pd.concat([var.head(3), var.tail(3)])[["scheme_name", "var_95_pct", "cvar_95_pct", "worst_day_pct"]]
    view["scheme_name"] = short(view["scheme_name"])
    view.columns = ["Fund (3 riskiest, then 3 safest)", "VaR 95 %", "CVaR 95 %", "Worst day %"]
    story += df_table(view.round(2), [8 * cm, 2.8 * cm, 2.8 * cm, 3 * cm])
    story += figure(CHARTS / "rolling_sharpe_chart.png",
                    "Figure 10. Rolling 90-day Sharpe ratio of the top 5 funds.")
    story += [P("A single Sharpe ratio hides how unstable a fund's risk-adjusted return is: over 90-day "
                "windows the ratio of each fund moves a long way.", body), P("Investor cohorts", h2),
              P("Investors were grouped by the year of their first transaction. The data starts on 1 Jan "
                "2024, so the 2024 group also contains earlier investors, and the 2025 group has at most "
                "five months of history, so only averages are comparable.", body)]
    cohort = cohort.rename(columns={
        "cohort": "Cohort", "investors": "Investors", "avg_months_in_data": "Avg months observed",
        "avg_sip_amount_inr": "Avg SIP (Rs.)", "total_invested_inr": "Invested (Rs.)",
        "total_redeemed_inr": "Redeemed (Rs.)", "invested_per_investor_inr": "Invested per investor (Rs.)"})
    story += df_table(cohort.round(0).astype(int, errors="ignore"),
                      [1.7 * cm, 2 * cm, 2.4 * cm, 2.2 * cm, 3 * cm, 3 * cm, 2.3 * cm])
    story += [P("Fund preference was close to even, with no clear difference between cohorts "
                "(see <font face='Courier'>cohort_fund_preference.csv</font>): the top fund of each cohort "
                "takes %s%% to %s%% of its transactions." % (
                    num(pref.groupby("cohort")["share_pct"].max().min(), 1),
                    num(pref.groupby("cohort")["share_pct"].max().max(), 1)), body),
              P("SIP continuation", h2)]
    at_risk = sip["at_risk"].astype(str).str.lower().eq("true")
    median_gap = sip["avg_gap_days"].median()
    text = ("%d investors have six or more SIP transactions. For %s%% of them (%d investors) the average gap "
            "between payments is above 35 days, so they are flagged at risk. The median average gap is %s days." % (
                len(sip), num(at_risk.mean() * 100, 1), int(at_risk.sum()), num(median_gap, 0)))
    if median_gap > 45:
        text += (" A real monthly SIP would show gaps near 30 days, so the SIP dates in this dataset do not "
                 "follow a monthly pattern, and the flag mostly reflects how the data was generated.")
    story += [P(text, body), P("Fund recommender", h2),
              P("<font face='Courier'>scripts/recommender.py</font> returns the three funds with the "
                "highest Sharpe ratio for a risk appetite. Low uses the Low risk level, Moderate uses "
                "Moderate and Moderately High, and High uses High and Very High.", body)]
    try:
        import recommender
        rows = [["Risk appetite", "Funds considered", "Top 3 funds (Sharpe ratio)"]]
        for level in ["Low", "Moderate", "High"]:
            top = recommender.recommend(level)
            names = "; ".join("%s (%s)" % (n, num(s, 2)) for n, s in zip(short(top["scheme_name"]), top["sharpe_ratio"]))
            rows.append([level, len(recommender.candidates(level)), names])
        story += table(rows, [2.8 * cm, 2.6 * cm, 11.2 * cm])
    except Exception as error:
        NOTES.append("recommender: " + repr(error))
        story += [P("(Recommender table could not be built.)", small)]
    story += [P("Sector concentration (HHI)", h2),
              P("The Herfindahl-Hirschman Index is the sum of the squared sector shares of a fund "
                "(10,000 means everything in one sector). Across %d equity funds it ranges from %s to %s "
                "(average %s), which is equal to between %s and %s evenly sized sectors." % (
                    len(hhi), num(hhi["hhi"].min(), 0), num(hhi["hhi"].max(), 0), num(hhi["hhi"].mean(), 0),
                    num(hhi["effective_sectors"].min(), 1), num(hhi["effective_sectors"].max(), 1)), body)]
    top3 = hhi.head(3)[["scheme_name", "stocks", "sectors", "hhi", "top_sector", "top_sector_pct"]].copy()
    top3["scheme_name"] = short(top3["scheme_name"])
    top3.columns = ["Most concentrated funds", "Stocks", "Sectors", "HHI", "Top sector", "Top sector %"]
    story += df_table(top3.round(1), [6 * cm, 1.6 * cm, 1.8 * cm, 1.8 * cm, 2.8 * cm, 2.6 * cm])
    story += figure(CHARTS / "sector_hhi_chart.png", "Figure 11. HHI of each equity fund.", 11 * cm)
    return story


def dashboard_section():
    story = [P("7. Dashboard", h1),
             P("The Power BI report <font face='Courier'>dashboard/bluestock_mf_dashboard.pbix</font> has four "
               "pages, each with slicers, plus a hidden drill-through page. It reads the cleaned CSV files, "
               "so it refreshes after the pipeline runs.", body)]
    pages = [("page_1.png", "Page 1. Industry Overview: AUM, SIP inflow, folio and scheme cards, AUM trend and AUM by fund house."),
             ("page_2.png", "Page 2. Fund Performance: risk vs return scatter plot, sortable scorecard and fund slicers."),
             ("page_3.png", "Page 3. Investor Analytics: amount by state, transaction type split, average SIP by age group and monthly volume."),
             ("page_4.png", "Page 4. SIP and Market Trends: SIP inflow against the Nifty 50, category heatmap, top 5 categories and SIP account growth.")]
    for file_name, text in pages:
        story += figure(DASH / file_name, text, 15 * cm)
    story += [P("Right-clicking a fund in the scorecard table and choosing Drill through opens a Fund Detail "
                "page with that fund's NAV line, score and rank.", body)]
    return story


def recommendations_section():
    story = [P("8. Recommendations", h1), P("For the platform", h2)]
    story += bullets([
        "Replace the simulated NAV and index series with the real history from mfapi.in and NSE before using "
        "Alpha, Beta, correlation or tracking error. The code is ready, and the pipeline's "
        "<font face='Courier'>--fetch-live</font> option shows how to refresh data.",
        "Show maximum drawdown and VaR beside the Sharpe ratio on the dashboard. A good Sharpe ratio can sit "
        "next to a fall of more than 30%.",
        "Always compare Regular and Direct plans separately. They have the same portfolio but different fees "
        "(for example 1.54% against 0.66% for SBI Bluechip).",
        "Rebalance the scorecard: Alpha and 3-year return overlap, so one of them could be replaced by "
        "a measure that adds new information, such as drawdown recovery time.",
        "Add automatic checks to the ETL (fund codes, date ranges, row counts) and run the pipeline on a "
        "schedule, for example every weekday evening.",
        "Use real SIP mandate dates before flagging investors as at risk of stopping.",
    ])
    story += [P("For anyone reading the results", h2)]
    story += bullets([
        "Rankings and scores compare funds only inside this dataset. They are not investment advice.",
        "Prefer funds whose Sharpe ratio is positive, whose drawdown you could live with, and whose "
        "expense ratio is low, and check these on real data.",
    ])
    return story


def limitations_section():
    story = [P("9. Limitations", h1)]
    story += bullets([
        "NAV series are simulated separately for each scheme. Funds, and the Nifty 50 and Nifty 100 "
        "series, do not move together, so Beta is about 0, Alpha equals each fund's own return, and tracking "
        "errors are 18% to 24%.",
        "The same fund in two plans can end very differently (the SBI Small Cap Regular and Direct plans "
        "ended 3 times apart), which would not happen with real data.",
        "The provided performance file does not match the NAV history.",
        "The NAV history covers 4.6 years, so no 5-year CAGR; the 3-year CAGR uses the last 756 trading days.",
        "Investor transactions are synthetic and cover Jan 2024 to May 2025 only.",
        "The AUM file covers the top 10 fund houses at 9 uneven dates, not the whole industry, and the "
        "folio file has 21 milestone points, not every month.",
        "Holdings show about 9 or 10 stocks per fund, a simplified version of real portfolios.",
        "Historical VaR assumes the past 4.6 years describe future risk.",
    ])
    return story


def appendix_section():
    story = [P("10. Deliverables and how to run", h1)]
    story += table([
        ["Deliverable", "Where"],
        ["D1 ETL pipeline script", "scripts/etl_pipeline.py, run_pipeline.py"],
        ["D2 SQLite database", "data/db/bluestock_mf.db (rebuilt by the pipeline), sql/schema.sql, sql/queries.sql"],
        ["D3 EDA notebook", "notebooks/03_eda_analysis.ipynb, reports/charts/"],
        ["D4 Performance metrics", "notebooks/04_performance_analytics.ipynb, data/processed/*.csv"],
        ["D5 Interactive dashboard", "dashboard/bluestock_mf_dashboard.pbix, Dashboard.pdf"],
        ["D6 Advanced analytics", "notebooks/05_advanced_analytics.ipynb, scripts/recommender.py"],
        ["D7 Report and slides", "reports/Final_Report.pdf, reports/Bluestock_MF_Presentation.pptx"],
    ], [5.2 * cm, 11.4 * cm])
    story += [P("To reproduce everything: install the libraries with "
                "<font face='Courier'>pip install -r requirements.txt</font> and run "
                "<font face='Courier'>python scripts/run_pipeline.py</font>.", body)]
    return story


SECTIONS = [cover, executive_summary, data_section, etl_section, eda_section, performance_section,
            advanced_section, dashboard_section, recommendations_section, limitations_section,
            appendix_section]


def main():
    story = []
    for builder in SECTIONS:
        try:
            story += builder()
        except Exception as error:
            NOTES.append(builder.__name__ + ": " + repr(error))
            story += [P("(The section '" + builder.__name__ + "' could not be built. See the build log.)", small)]
        if builder not in (cover, data_section, etl_section):
            story.append(PageBreak())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title="Bluestock Mutual Fund Analytics Platform - Final Report", author="Mehwish")
    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=footer)
    print("Saved", OUT)
    print("Problems found:", NOTES if NOTES else "none")


if __name__ == "__main__":
    main()
