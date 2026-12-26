# data

- `raw/`: original files, never edited. Ten provided datasets (`01_` to `10_`) and six live NAV files (`live_nav_<code>.csv`).
- `processed/`: cleaned files (`clean_*.csv`) and computed results. Written by `scripts/etl_pipeline.py` and `scripts/compute_metrics.py`.
- `db/`: the SQLite database. It is ignored by Git (see `.gitignore`) and rebuilt by `python scripts/run_pipeline.py`.

See `../data_dictionary.md` for every column.
