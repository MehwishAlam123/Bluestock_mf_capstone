# scripts

| Script | What it does |
|---|---|
| `run_pipeline.py` | Runs the ETL, then the metrics. Add `--fetch-live` to refresh live NAV first. |
| `etl_pipeline.py` | Cleans raw files and builds the SQLite database. |
| `compute_metrics.py` | Returns, CAGR, Sharpe, Sortino, Alpha, Beta, drawdown, VaR, CVaR, scorecard. |
| `live_nav_fetch.py` | Downloads NAV history from mfapi.in for six schemes. |
| `data_ingestion.py` | Loads and summarises the ten raw datasets. |
| `recommender.py` | Top 3 funds by Sharpe ratio for a risk appetite (Low, Moderate, High). |

All scripts find the project folder from their own location, so they run from anywhere.
