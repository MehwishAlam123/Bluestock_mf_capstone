# Bluestock Mutual Fund Analytics Platform

Capstone project for Bluestock Fintech: an end-to-end pipeline that loads public mutual fund data
(AMFI India, mfapi.in, NSE and BSE based datasets), cleans it, stores it in a SQLite database,
measures fund performance and risk, and shows the results in a 4-page Power BI dashboard.

**Educational project. Not financial advice. Mutual fund investments are subject to market risks.**

## What is in this repository

| Folder or file | What it holds |
|---|---|
| `data/raw/` | The 10 provided CSV datasets and 6 live NAV files fetched from mfapi.in |
| `data/processed/` | Cleaned CSVs and all computed results (returns, Sharpe, drawdown, VaR, scorecard and more) |
| `data/db/` | `bluestock_mf.db`, the SQLite database (included in the repository, and rebuilt by the pipeline) |
| `scripts/` | The pipeline: `etl_pipeline.py`, `compute_metrics.py`, `run_pipeline.py`, `live_nav_fetch.py`, `data_ingestion.py`, `recommender.py` |
| `sql/` | `schema.sql` (10 tables) and `queries.sql` (10 analytical queries) |
| `notebooks/` | 5 notebooks: ingestion, cleaning, EDA, performance analytics, advanced analytics |
| `dashboard/` | `bluestock_mf_dashboard.pbix`, `Dashboard.pdf` and one PNG per page |
| `reports/` | Final report, presentation and all chart PNGs (`reports/charts/`) |
| `data_dictionary.md` | Every table and column explained |
| `requirements.txt` | Python libraries needed |

## Setup

1. Install Python 3.10 or newer.
2. Open a terminal in the project folder and install the libraries:

~~~
pip install -r requirements.txt
~~~

## How to run the pipeline

~~~
python scripts/run_pipeline.py
~~~

This runs two stages in order and stops with a clear message if one fails:

1. `etl_pipeline.py` cleans the raw files, writes `data/processed/clean_*.csv` and builds `data/db/bluestock_mf.db`.
2. `compute_metrics.py` calculates returns, Sharpe, Sortino, Alpha and Beta, maximum drawdown, VaR and CVaR, and the fund scorecard.

To refresh the live NAV files from the internet first, add a flag:

~~~
python scripts/run_pipeline.py --fetch-live
~~~

Fund recommender (risk appetite Low, Moderate or High, optional plan):

~~~
python scripts/recommender.py High Direct
~~~

## How to open the dashboard

1. Install Power BI Desktop (free, Windows only).
2. Open `dashboard/bluestock_mf_dashboard.pbix`.
3. Click **Refresh** on the Home tab to reload the data from `data/processed/`.
4. If Power BI cannot find the files, click **Transform data**, then **Data source settings**, and point each source to the `data/processed` folder on your computer.

The four pages are Industry Overview, Fund Performance, Investor Analytics, and SIP and Market Trends.
A hidden page, Fund Detail, opens by right-clicking a fund in the scorecard table and choosing Drill through.
`dashboard/Dashboard.pdf` is a static copy.

## Headline numbers

- Monthly SIP inflow grew from Rs. 11,517 crore (Jan 2022) to Rs. 31,002 crore (Dec 2025), 2.69 times.
- Mutual fund folios grew from 13.26 crore to 26.12 crore, about 70% of them equity.
- SBI is the largest fund house (Rs. 12.50 lakh crore), then ICICI Prudential (10.74) and HDFC (9.30).
- Liquid funds took in about Rs. 451,275 crore in FY 2024-25, over four times the next category.
- T30 cities hold 66.7% of SIP money and 66.7% of investors.

## Limitations (please read before using the results)

- The fund NAV series are simulated, so different funds do not move together. Correlations between funds are about 0, even for two Nifty 50 index funds.
- As a result, Beta is about 0 for every fund, Alpha is simply each fund's own return, and tracking errors are 18% to 24%.
- The provided `07_scheme_performance.csv` does not match the NAV history (3-year return correlation 0.11), so all results here are recalculated from the NAV data.
- The NAV history covers 4.6 years, so a 5-year CAGR cannot be computed.
- Investor transactions run from Jan 2024 to May 2025 and are synthetic.
- The AUM file covers the top 10 fund houses at 9 uneven snapshot dates, not the whole industry.
- The fund master has no Hybrid funds, 32 Regular and 8 Direct plans, and five risk levels.
