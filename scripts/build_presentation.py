"""Build reports/Bluestock_MF_Presentation.pptx (12 slides) from the saved result files."""
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parent.parent
PROC = BASE / "data" / "processed"
CHARTS = BASE / "reports" / "charts"
DASH = BASE / "dashboard"
OUT = BASE / "reports" / "Bluestock_MF_Presentation.pptx"

NAVY = RGBColor.from_string("1F3A5F")
DEEP = RGBColor.from_string("2C4A73")
TEAL = RGBColor.from_string("2A7F8E")
AMBER = RGBColor.from_string("B9770E")
TINT = RGBColor.from_string("EEF3F8")
WARM = RGBColor.from_string("FBF1DE")
INK = RGBColor.from_string("2B3542")
MUTED = RGBColor.from_string("5B6775")
WHITE = RGBColor.from_string("FFFFFF")
ICE = RGBColor.from_string("CADCFC")
NOTES = []


def load(name):
    path = PROC / name
    if not path.exists():
        raise FileNotFoundError(name + " is missing in data/processed")
    return pd.read_csv(path)


def short_name(name):
    return re.sub(" - .*", "", str(name))


def num(value, digits=1):
    return format(value, ",." + str(digits) + "f")


# ------------------------------------------------------------------ helpers
def new_slide(prs, title, dark=False, top=0.4, height=0.9, size=36, notes=""):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = NAVY if dark else WHITE
    shape = slide.shapes.title
    shape.left, shape.top, shape.width, shape.height = Inches(0.55), Inches(top), Inches(12.2), Inches(height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    run = paragraph.add_run()
    run.text = title
    run.font.name = "Cambria"
    run.font.size = Pt(size)
    run.font.bold = True
    run.font.color.rgb = WHITE if dark else NAVY
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def box(slide, x, y, w, h, fill=TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, line=None):
    item = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    item.fill.solid()
    item.fill.fore_color.rgb = fill
    if line is None:
        item.line.fill.background()
    else:
        item.line.color.rgb = line
        item.line.width = Pt(1.25)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        item.adjustments[0] = radius
    item.shadow.inherit = False
    return item


def text(slide, x, y, w, h, content, size=14, bold=False, color=INK, font="Calibri",
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    box_ = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box_.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = anchor
    paragraphs = content if isinstance(content, list) else [content]
    for i, line in enumerate(paragraphs):
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(4)
        run = paragraph.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box_


def card(slide, x, y, w, h, heading, body, fill=TINT, head_color=NAVY, body_color=INK, head_size=18,
         body_size=14):
    box(slide, x, y, w, h, fill)
    text(slide, x + 0.25, y + 0.2, w - 0.5, 0.55, heading, size=head_size, bold=True, color=head_color,
         font="Cambria", anchor=MSO_ANCHOR.TOP)
    text(slide, x + 0.25, y + 0.2 + 0.55, w - 0.5, h - 0.95, body, size=body_size, color=body_color)


def stat(slide, x, y, w, h, value, label, fill=TINT, value_color=NAVY, label_color=MUTED, size=36):
    box(slide, x, y, w, h, fill)
    text(slide, x + 0.25, y + 0.12, w - 0.5, 0.75, value, size=size, bold=True, color=value_color,
         font="Cambria", anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.25, y + 0.9, w - 0.5, h - 1.0, label, size=14, color=label_color)


def picture(slide, name, x, y, w, h, folder, alt):
    path = folder / name
    if not path.exists():
        NOTES.append("missing picture: " + name)
        text(slide, x, y, w, h, "(Picture not found: " + name + ")", size=14, color=MUTED)
        return
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    pic = slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                                   Inches(pw), Inches(ph))
    pic._element.nvPicPr.cNvPr.set("descr", alt)


def caption(slide, x, y, w, content):
    text(slide, x, y, w, 0.3, content, size=12, color=MUTED, italic=True)


# ------------------------------------------------------------------- slides
def slide_title(prs):
    slide = new_slide(prs, "Mutual Fund Analytics Platform", dark=True, top=1.7, height=1.3, size=48,
                      notes="Introduce yourself and the project: a platform that cleans public mutual fund "
                            "data, measures fund performance and risk, and shows the results in a dashboard.")
    text(slide, 0.55, 3.15, 12.2, 0.5, "Bluestock Fintech capstone project", size=24, color=ICE)
    text(slide, 0.55, 3.75, 12.2, 0.4, "Prepared by Mehwish | " + time.strftime("%B %Y"), size=16, color=ICE)
    for i, (value, label) in enumerate([("40", "mutual fund schemes"), ("10", "datasets loaded and cleaned"),
                                        ("4.6 years", "of daily NAV history")]):
        x = 0.55 + i * 4.15
        box(slide, x, 4.85, 3.9, 1.6, DEEP)
        text(slide, x + 0.3, 5.0, 3.3, 0.75, value, size=36, bold=True, color=WHITE, font="Cambria",
             anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.3, 5.8, 3.3, 0.4, label, size=14, color=ICE)


def slide_problem(prs):
    slide = new_slide(prs, "Five problems, one platform",
                      notes="Walk through the five business problems from the brief and how each one is "
                            "solved in this project.")
    items = [("P1", "Data fragmentation", "ETL pipeline and one SQLite database"),
             ("P2", "Performance comparison gap", "Sharpe, Sortino, drawdown and a 0 to 100 scorecard"),
             ("P3", "No benchmark tracking", "Alpha, Beta and tracking error against Nifty indices"),
             ("P4", "Investor behaviour blind spot", "Cohorts, SIP continuity and demographic charts"),
             ("P5", "Slow reporting", "Four-page Power BI dashboard with slicers")]
    for i, (tag, head, fix) in enumerate(items):
        x = 0.55 + i * 2.48
        box(slide, x, 1.6, 2.3, 4.0, TINT)
        circle = box(slide, x + 0.25, 1.85, 0.7, 0.7, TEAL, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.25, 1.85, 0.7, 0.7, tag, size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.25, 2.8, 1.85, 0.95, head, size=16, bold=True, color=NAVY, font="Cambria")
        text(slide, x + 0.25, 3.85, 1.85, 0.3, "Solved by", size=12, color=MUTED, italic=True)
        text(slide, x + 0.25, 4.15, 1.85, 1.3, fix, size=14, color=INK)
    box(slide, 0.55, 5.85, 12.2, 1.0, NAVY)
    text(slide, 0.85, 5.85, 11.6, 1.0,
         "Objective: one platform to compare funds on risk and return, against benchmarks, in live dashboards.",
         size=18, bold=False, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)


def slide_data(prs):
    names = ["clean_fund_master", "clean_nav", "clean_aum", "clean_sip_inflows", "clean_category_inflows",
             "clean_folio_count", "clean_performance", "clean_transactions", "clean_portfolio_holdings",
             "clean_benchmark_indices"]
    total_rows = sum(len(load(n + ".csv")) for n in names)
    slide = new_slide(prs, "Ten datasets, real and simulated",
                      notes="Explain which data is real (AMFI figures), which is simulated (NAV paths and "
                            "investor transactions), and that six live NAV histories were fetched from mfapi.in.")
    stats = [("10", "datasets"), (num(total_rows, 0), "rows in total"), ("40", "fund schemes"),
             ("4.6 years", "of daily NAV")]
    for i, (value, label) in enumerate(stats):
        stat(slide, 0.55 + i * 3.125, 1.65, 2.825, 1.6, value, label)
    cards = [("Real (AMFI)", "AUM of 10 fund houses, monthly SIP inflow, industry folios and category inflows."),
             ("Simulated", "Daily NAV paths for 40 schemes, and the transactions of 5,000 investors."),
             ("Live (mfapi.in)", "NAV history of six schemes, fetched by script. The scheme codes in the brief "
                                 "had to be corrected.")]
    for i, (head, body) in enumerate(cards):
        card(slide, 0.55 + i * 4.15, 3.75, 3.9, 2.5, head, body, body_size=16)


def slide_architecture(prs):
    slide = new_slide(prs, "From raw files to dashboard",
                      notes="Describe the five stages. Stress that one command, run_pipeline.py, rebuilds "
                            "the clean files, the database and all metrics.")
    steps = [("Extract", "10 CSV files and live NAV from mfapi.in"),
             ("Transform", "Clean dates, check values, add daily returns"),
             ("Load", "SQLite database with 10 tables, keys and indexes"),
             ("Analyse", "Returns, Sharpe, Sortino, drawdown, VaR, scorecard"),
             ("Visualise", "Four-page Power BI dashboard")]
    for i, (head, body) in enumerate(steps):
        x = 0.55 + i * 2.5
        box(slide, x, 1.65, 2.2, 2.5, TINT)
        text(slide, x + 0.2, 1.85, 1.8, 0.5, head, size=20, bold=True, color=TEAL, font="Cambria")
        text(slide, x + 0.2, 2.5, 1.8, 1.5, body, size=16, color=INK)
        if i < 4:
            box(slide, x + 2.23, 2.75, 0.24, 0.3, AMBER, shape=MSO_SHAPE.RIGHT_ARROW)
    box(slide, 0.55, 4.55, 12.2, 1.8, TINT)
    text(slide, 0.9, 4.85, 5.2, 1.2, "One command rebuilds the clean files, the database and every metric.",
         size=18, bold=True, color=NAVY, font="Cambria", anchor=MSO_ANCHOR.MIDDLE)
    box(slide, 6.5, 4.9, 5.9, 1.1, NAVY)
    text(slide, 6.5, 4.9, 5.9, 1.1, "python scripts/run_pipeline.py", size=20, color=WHITE,
         font="Courier New", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def slide_eda_nav(prs):
    nav = load("clean_nav.csv")
    master = load("clean_fund_master.csv")
    nav["rebased"] = nav["nav"] / nav.groupby("amfi_code")["nav"].transform("first") * 100
    end = (nav.groupby("amfi_code")["rebased"].last().rename("end").reset_index()
           .merge(master[["amfi_code", "category", "sub_category"]], on="amfi_code"))
    equity, debt = end[end["category"] == "Equity"], end[end["category"] == "Debt"]
    returns = nav.pivot(index="date", columns="amfi_code", values="daily_return_pct")
    off_diagonal = returns.corr().values[~np.eye(returns.shape[1], dtype=bool)]
    by_sub = end.groupby("sub_category")["end"].mean().sort_values()
    slide = new_slide(prs, "Equity funds spread, debt stays steady",
                      notes="NAV of all 40 funds rebased to 100. Point out the wide equity spread, the smooth "
                            "debt lines, and that funds do not move together, which shows the data is simulated.")
    picture(slide, "01_nav_trend_all_funds.png", 0.55, 1.55, 7.2, 4.9, CHARTS,
            "Line chart of the NAV of 40 funds, each starting at 100")
    caption(slide, 0.55, 6.55, 7.2, "NAV of all 40 funds, rebased to 100 on the first day")
    findings = [
        ("Wide spread", "Equity funds ended between %s and %s. Debt funds ended between %s and %s." % (
            num(equity["end"].min(), 0), num(equity["end"].max(), 0), num(debt["end"].min(), 0),
            num(debt["end"].max(), 0))),
        ("Funds move independently", "Average correlation of daily returns between funds: %s. Real funds "
                                     "would be strongly positive." % num(off_diagonal.mean(), 2)),
        ("Highest and lowest growth", "%s funds grew most (average %s). %s funds grew least (%s)." % (
            by_sub.index[-1], num(by_sub.iloc[-1], 0), by_sub.index[0], num(by_sub.iloc[0], 0))),
    ]
    for i, (head, body) in enumerate(findings):
        card(slide, 8.0, 1.55 + i * 1.75, 4.75, 1.55, head, body, head_size=16)


def slide_eda_sip(prs):
    sip = load("clean_sip_inflows.csv").sort_values("month")
    folio = load("clean_folio_count.csv").sort_values("month")
    first, last = sip["sip_inflow_crore"].iloc[0], sip["sip_inflow_crore"].iloc[-1]
    peak = sip.loc[sip["yoy_growth_pct"].idxmax()]
    last_growth = sip["yoy_growth_pct"].dropna().iloc[-1]
    f0, f1 = folio["total_folios_crore"].iloc[0], folio["total_folios_crore"].iloc[-1]
    equity_share = folio["equity_folios_crore"].iloc[-1] / f1 * 100
    slide = new_slide(prs, "SIP inflow grew %s times" % num(last / first, 1),
                      notes="Monthly SIP inflow and industry folios, both from AMFI data. Growth in percent "
                            "has slowed because the base got bigger, but inflows kept rising.")
    picture(slide, "04_sip_inflow_trend.png", 0.55, 1.55, 7.2, 4.9, CHARTS,
            "Line chart of monthly SIP inflow from January 2022 to December 2025")
    caption(slide, 0.55, 6.55, 7.2, "Monthly SIP inflow, January 2022 to December 2025")
    stat(slide, 8.0, 1.55, 4.75, 1.55, num(last / first, 2) + "x",
         "SIP inflow, Rs. %s to Rs. %s crore" % (num(first, 0), num(last, 0)))
    stat(slide, 8.0, 3.3, 4.75, 1.55, num(f1 / f0, 2) + "x",
         "Folios, %s to %s crore (%s%% equity)" % (num(f0, 2), num(f1, 2), num(equity_share, 0)))
    stat(slide, 8.0, 5.05, 4.75, 1.55, num(peak["yoy_growth_pct"], 0) + "%",
         "Peak yearly SIP growth (%s), %s%% by the last month" % (peak["month"], num(last_growth, 0)),
         fill=WARM, value_color=AMBER)


def slide_scorecard(prs):
    card_df = load("fund_scorecard.csv").sort_values("score", ascending=False).head(5)
    slide = new_slide(prs, "Scorecard: the top five funds",
                      notes="The score is a weighted ranking of five measures. Mention that Alpha and 3-year "
                            "return overlap here, so return effectively counts twice.")
    header = ["Rank", "Fund", "Sub-category", "Score", "3-yr CAGR %", "Sharpe", "Max drawdown %"]
    widths = [0.9, 4.3, 2.0, 1.1, 1.5, 1.1, 1.3]
    rows = [header]
    for _, r in card_df.iterrows():
        rows.append([str(int(r["overall_rank"])), short_name(r["scheme_name"]), r["sub_category"],
                     num(r["score"], 1), num(r["cagr_3yr_pct"], 1), num(r["sharpe_ratio"], 2),
                     num(r["max_drawdown_pct"], 1)])
    shape = slide.shapes.add_table(len(rows), len(header), Inches(0.55), Inches(1.6), Inches(12.2),
                                   Inches(0.5 * len(rows)))
    table = shape.table
    for c, width in enumerate(widths):
        table.columns[c].width = Inches(width)
    for r_i, row in enumerate(rows):
        table.rows[r_i].height = Inches(0.5)
        for c_i, value in enumerate(row):
            cell = table.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r_i == 0 else (WHITE if r_i % 2 else TINT)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if c_i in (1, 2) else PP_ALIGN.CENTER
            run = paragraph.add_run()
            run.text = value
            run.font.name = "Calibri"
            run.font.size = Pt(14)
            run.font.bold = r_i == 0
            run.font.color.rgb = WHITE if r_i == 0 else INK
    box(slide, 0.55, 5.05, 12.2, 1.7, TINT)
    text(slide, 0.85, 5.25, 2.6, 0.4, "How the score works", size=18, bold=True, color=NAVY, font="Cambria")
    text(slide, 0.85, 5.75, 11.6, 0.9,
         "Score out of 100 = 30% 3-year return + 25% Sharpe + 20% Alpha + 15% low expense ratio + "
         "10% small drawdown. Each measure is ranked across the 40 funds.", size=14, color=INK)


def slide_risk(prs):
    card_df = load("fund_scorecard.csv")
    dd = load("max_drawdown.csv").sort_values("max_drawdown_pct").iloc[0]
    var = load("var_cvar_report.csv").sort_values("var_95_pct").iloc[0]
    by_sub = card_df.groupby("sub_category")["sharpe_ratio"].mean().sort_values()
    negative = int((card_df["sharpe_ratio"] < 0).sum())
    slide = new_slide(prs, "Risk: more than the Sharpe ratio",
                      notes="Sharpe ratio by sub-category, plus the worst fall from a peak and the worst "
                            "Value at Risk. A good Sharpe ratio can sit next to a very deep fall.")
    data = CategoryChartData()
    data.categories = list(by_sub.index)
    data.add_series("Average Sharpe ratio", [round(float(v), 2) for v in by_sub.values])
    frame = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.55), Inches(1.55), Inches(7.4),
                                   Inches(5.1), data)
    chart = frame.chart
    chart.has_legend = False
    chart.has_title = True
    chart.chart_title.text_frame.text = "Average Sharpe ratio by sub-category"
    title_font = chart.chart_title.text_frame.paragraphs[0].runs[0].font
    title_font.size, title_font.bold, title_font.name = Pt(14), True, "Calibri"
    title_font.color.rgb = NAVY
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    labels = plot.data_labels
    labels.number_format, labels.number_format_is_linked = "0.00", False
    labels.font.size, labels.font.name = Pt(12), "Calibri"
    labels.font.color.rgb = INK
    labels.position = XL_LABEL_POSITION.OUTSIDE_END
    series = plot.series[0]
    series.invert_if_negative = False
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = TEAL
    for axis in (chart.category_axis, chart.value_axis):
        axis.tick_labels.font.size = Pt(11)
        axis.tick_labels.font.name = "Calibri"
        axis.tick_labels.font.color.rgb = MUTED
    chart.value_axis.has_major_gridlines = False
    show_every_label(chart.category_axis)
    chart.category_axis.has_major_gridlines = False
    stat(slide, 8.3, 1.55, 4.45, 1.6, "%d of %d" % (negative, len(card_df)),
         "funds had a negative Sharpe ratio (below the 6.5% safe rate)")
    stat(slide, 8.3, 3.35, 4.45, 1.6, num(dd["max_drawdown_pct"], 1) + "%",
         "deepest fall from a peak: " + short_name(dd["scheme_name"]), fill=WARM, value_color=AMBER)
    stat(slide, 8.3, 5.15, 4.45, 1.6, num(var["var_95_pct"], 2) + "%",
         "worst daily Value at Risk (95%): " + short_name(var["scheme_name"]))


def show_every_label(axis):
    """Ask PowerPoint to draw every category label instead of skipping some."""
    element = axis._element
    if element.find(qn("c:tickLblSkip")) is not None:
        return
    skip = element.makeelement(qn("c:tickLblSkip"), {"val": "1"})
    anchor = element.find(qn("c:lblOffset"))
    if anchor is not None:
        anchor.addnext(skip)


def dashboard_pair(prs, title, pages, notes):
    slide = new_slide(prs, title, notes=notes)
    for i, (file_name, head, body) in enumerate(pages):
        x = 0.55 + i * 6.25
        picture(slide, file_name, x, 1.5, 5.95, 3.45, DASH, head + " page of the Power BI dashboard")
        text(slide, x, 5.15, 5.95, 0.4, head, size=18, bold=True, color=NAVY, font="Cambria")
        text(slide, x, 5.65, 5.95, 1.2, body, size=14, color=INK)


def slide_dash_one(prs):
    dashboard_pair(prs, "Dashboard: industry and funds", [
        ("page_1.png", "Industry Overview",
         "Four KPI cards, AUM trend and AUM by fund house, with fund house and date slicers."),
        ("page_2.png", "Fund Performance",
         "Risk against return, a sortable scorecard and slicers for fund house, category and plan.")],
        "Show pages 1 and 2 of the Power BI report. Mention the drill-through from the scorecard to a fund page.")


def slide_dash_two(prs):
    dashboard_pair(prs, "Dashboard: investors and SIP trends", [
        ("page_3.png", "Investor Analytics",
         "Amount by state, transaction type split, average SIP by age group and monthly volume."),
        ("page_4.png", "SIP and Market Trends",
         "SIP inflow against the Nifty 50, category heatmap, top 5 categories and SIP accounts growth.")],
        "Show pages 3 and 4. Point out that every page has slicers.")


def slide_findings(prs):
    sip = load("clean_sip_inflows.csv").sort_values("month")
    cat = load("clean_category_inflows.csv").groupby("category")["net_inflow_crore"].sum().sort_values(ascending=False)
    card_df = load("fund_scorecard.csv").sort_values("score", ascending=False)
    dd = load("max_drawdown.csv").sort_values("max_drawdown_pct").iloc[0]
    tx = load("clean_transactions.csv")
    sip_tx = tx[tx["transaction_type"] == "SIP"]
    tier = sip_tx.groupby("city_tier")["amount_inr"].sum()
    top = card_df.iloc[0]
    negative = int((card_df["sharpe_ratio"] < 0).sum())
    slide = new_slide(prs, "Key findings",
                      notes="Summarise the five findings and finish with the limitation: the data is simulated, "
                            "so the conclusions are about method, not about real funds.")
    cards = [
        ("SIP inflow keeps rising", "From Rs. %s to Rs. %s crore a month, %sx in four years." % (
            num(sip["sip_inflow_crore"].iloc[0], 0), num(sip["sip_inflow_crore"].iloc[-1], 0),
            num(sip["sip_inflow_crore"].iloc[-1] / sip["sip_inflow_crore"].iloc[0], 1)), TINT, NAVY),
        ("Liquid funds dominate", "Rs. %s crore of inflow in FY 2024-25, %sx the next category." % (
            num(cat.iloc[0], 0), num(cat.iloc[0] / cat.iloc[1], 1)), TINT, NAVY),
        ("Risk and reward go together", "Debt is smooth. Equity grew most but fell as deep as %s%%." % (
            num(dd["max_drawdown_pct"], 0)), TINT, NAVY),
        ("Scorecard leader", "%s, score %s. %d of %d funds earned less than the safe rate." % (
            short_name(top["scheme_name"]), num(top["score"], 1), negative, len(card_df)), TINT, NAVY),
        ("Investors look alike", "T30 cities hold %s%% of SIP money. The average SIP is similar at every age." % (
            num(tier.get("T30", 0) / tier.sum() * 100, 0)), TINT, NAVY),
        ("Limitation: simulated prices", "Funds and indices do not move together, so Beta is about 0 and Alpha "
                                         "is not skill.", WARM, AMBER),
    ]
    for i, (head, body, fill, head_color) in enumerate(cards):
        x = 0.55 + (i % 3) * 4.15
        y = 1.7 + (i // 3) * 2.45
        card(slide, x, y, 3.9, 2.15, head, body, fill=fill, head_color=head_color, head_size=18,
             body_size=16)


def slide_thanks(prs):
    slide = new_slide(prs, "Thank you", dark=True, top=1.8, height=1.2, size=54,
                      notes="Close by inviting questions. Repository and report are in the GitHub project.")
    text(slide, 0.55, 3.1, 12.2, 0.5, "Questions and feedback are welcome", size=24, color=ICE)
    text(slide, 0.55, 3.75, 12.2, 0.4, "github.com/MehwishAlam123/Bluestock_mf_capstone", size=18, color=WHITE)
    for i, label in enumerate(["ETL pipeline", "SQLite database", "Power BI dashboard", "Final report"]):
        x = 0.55 + i * 3.1
        box(slide, x, 4.8, 2.9, 0.9, DEEP)
        text(slide, x, 4.8, 2.9, 0.9, label, size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
    text(slide, 0.55, 6.5, 12.2, 0.4,
         "Educational project. Parts of the data are simulated. Not financial advice.", size=12, color=ICE)


BUILDERS = [slide_title, slide_problem, slide_data, slide_architecture, slide_eda_nav, slide_eda_sip,
            slide_scorecard, slide_risk, slide_dash_one, slide_dash_two, slide_findings, slide_thanks]


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for builder in BUILDERS:
        before = len(prs.slides)
        try:
            builder(prs)
        except Exception as error:
            NOTES.append(builder.__name__ + ": " + repr(error))
            if len(prs.slides) == before:
                new_slide(prs, "(This slide could not be built)")
            last = prs.slides[len(prs.slides) - 1]
            text(last, 0.55, 6.9, 12.2, 0.4, "Part of this slide could not be built: " + builder.__name__,
                 size=12, color=AMBER)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT))
    print("Saved", OUT, "with", len(prs.slides), "slides")
    print("Problems found:", NOTES if NOTES else "none")


if __name__ == "__main__":
    main()
