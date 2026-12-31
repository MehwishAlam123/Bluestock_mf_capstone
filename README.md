# Bluestock Mutual Fund Analytics Platform



An end-to-end analytics pipeline for mutual fund data: ingestion, cleaning, SQL storage, performance and risk analysis, and reporting. Built as a capstone project for Bluestock Fintech.



## Overview

| Area | Details |
|---|---|
| **Data** | 10 CSV datasets and 6 live NAV files from [mfapi.in](https://www.mfapi.in/) |
| **Storage** | SQLite database with 10 tables and 10 analytical SQL queries |
| **Metrics** | CAGR, Sharpe, Sortino, Alpha, Beta, maximum drawdown, VaR, CVaR |
| **Tools** | Fund scorecard and risk-based fund recommender |
| **Reporting** | 4-page Power BI dashboard, final report and presentation |

## Architecture

```mermaid
flowchart LR
    A[Raw CSVs and mfapi.in] --> B[Cleaning: etl_pipeline.py]
    B --> C[(SQLite database)]
    B --> D[Clean CSVs]
    D --> E[Metrics: compute_metrics.py]
    E --> F[Scorecard and recommender]
    D --> G[Power BI dashboard]
    E --> G
```

## Key findings

- Monthly SIP inflow grew **2.69 times**, from Rs. 11,517 crore (Jan 2022) to Rs. 31,002 crore (Dec 2025).
- Mutual fund folios grew from **13.26 crore to 26.12 crore**, about 70% of them equity.
- **SBI** is the largest fund house (Rs. 12.50 lakh crore), followed by ICICI Prudential (10.74) and HDFC (9.30).
- Liquid funds received about **Rs. 451,275 crore** in FY 2024-25, over four times the next category.
- T30 cities account for **66.7%** of SIP money in the investor dataset.

![Monthly SIP inflow](reports/charts/04_sip_inflow_trend.png)

## Fund scorecard

Each fund is scored out of 100 using percentile ranks:

| Factor | Weight |
|---|---|
| 3-year CAGR | 30% |
| Sharpe ratio | 25% |
| Alpha | 20% |
| Expense ratio (lower is better) | 15% |
| Maximum drawdown (smaller is better) | 10% |

## Getting started

**Requirements:** Python 3.10 or newer. Power BI Desktop (Windows) is needed only for the dashboard.

```bash
git clone https://github.com/MehwishAlam123/Bluestock_mf_capstone.git
cd Bluestock_mf_capstone
pip install -r requirements.txt
python scripts/run_pipeline.py
```

To refresh the live NAV data before running:

```bash
python scripts/run_pipeline.py --fetch-live
```

### Fund recommender

```bash
python scripts/recommender.py High Direct
```

The first argument is the risk appetite (`Low`, `Moderate` or `High`). The second, the plan, is optional. It returns up to three funds ranked by Sharpe ratio.

### Dashboard

Open `dashboard/bluestock_mf_dashboard.pbix`, then click **Refresh**. If the data is not found, point the data sources to your local `data/processed` folder.

Pages: Industry Overview, Fund Performance, Investor Analytics, SIP and Market Trends, plus a hidden drill-through page for fund details.

## Repository structure

```text
├── data/
│   ├── raw/            # Source datasets and live NAV files
│   ├── processed/      # Cleaned data and computed metrics
│   └── db/             # SQLite database
├── notebooks/          # Ingestion, cleaning, EDA, performance, advanced analytics
├── scripts/            # Pipeline, metrics and recommender
├── sql/                # Schema and analytical queries
├── dashboard/          # Power BI report and exports
├── reports/            # Final report, presentation and charts
├── data_dictionary.md  # Table and column definitions
└── requirements.txt
```

## Limitations

- Fund NAV series are simulated independently, so correlations between funds are about 0. As a result, Beta is about 0 and tracking errors are high (18% to 24%).
- `07_scheme_performance.csv` does not match the NAV history, so performance metrics are recalculated from NAV data.
- NAV history covers 4.6 years, so 5-year CAGR cannot be computed.
- Investor transactions (Jan 2024 to May 2025) are synthetic.
- AUM data covers only the top 10 fund houses at uneven snapshot dates.

## Documentation

- [Final report](reports/Final_Report.pdf)
- [Presentation](reports/Bluestock_MF_Presentation.pptx)
- [Data dictionary](data_dictionary.md)

## Author

**Mehwish Alam** · [GitHub](https://github.com/MehwishAlam123) · [Portfolio](https://mehwish-portfolio-eight.vercel.app/)
