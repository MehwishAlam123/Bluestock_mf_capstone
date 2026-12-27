# data

- `raw/`: original files, never edited. Ten provided datasets (`01_` to `10_`) and six live NAV files (`live_nav_<code>.csv`).
- `processed/`: cleaned files (`clean_*.csv`) and computed results. Written by `scripts/etl_pipeline.py` and `scripts/compute_metrics.py`.
- `db/`: the SQLite database. It is small enough to be included in the repository, and `python scripts/run_pipeline.py` rebuilds it.

See `../data_dictionary.md` for every column.
