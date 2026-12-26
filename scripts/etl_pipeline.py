"""ETL pipeline: raw CSV files -> cleaned CSV files -> SQLite database."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW = BASE_DIR / "data" / "raw"
PROCESSED = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SCHEMA = BASE_DIR / "sql" / "schema.sql"

# Files that only need light tidying: raw name -> clean name
SIMPLE_FILES = {
    "01_fund_master.csv": "clean_fund_master.csv",
    "03_aum_by_fund_house.csv": "clean_aum.csv",
    "04_monthly_sip_inflows.csv": "clean_sip_inflows.csv",
    "05_category_inflows.csv": "clean_category_inflows.csv",
    "06_industry_folio_count.csv": "clean_folio_count.csv",
    "09_portfolio_holdings.csv": "clean_portfolio_holdings.csv",
    "10_benchmark_indices.csv": "clean_benchmark_indices.csv",
}

# Database table -> clean file that fills it (dim_fund first, others point to it)
LOAD_PLAN = [
    ("dim_fund", "clean_fund_master.csv"),
    ("fact_nav", "clean_nav.csv"),
    ("fact_transactions", "clean_transactions.csv"),
    ("fact_performance", "clean_performance.csv"),
    ("fact_portfolio", "clean_portfolio_holdings.csv"),
    ("fact_aum", "clean_aum.csv"),
    ("fact_sip_industry", "clean_sip_inflows.csv"),
    ("fact_category_inflows", "clean_category_inflows.csv"),
    ("fact_folio_count", "clean_folio_count.csv"),
    ("fact_benchmark", "clean_benchmark_indices.csv"),
]


def read_raw(name):
    """Read one raw CSV, with a clear message if it is missing."""
    path = RAW / name
    if not path.exists():
        raise FileNotFoundError("Missing raw file: " + str(path))
    return pd.read_csv(path)


def strip_text(table):
    """Remove spaces at the start and end of every text column."""
    for column in table.columns:
        if pd.api.types.is_string_dtype(table[column]):
            table[column] = table[column].str.strip()
    return table


def clean_nav():
    """Real dates, sorted, no duplicates, NAV above 0, daily return added."""
    nav = strip_text(read_raw("02_nav_history.csv"))
    nav["date"] = pd.to_datetime(nav["date"])
    nav = nav.sort_values(["amfi_code", "date"])
    before = len(nav)
    nav = nav.drop_duplicates(subset=["amfi_code", "date"])
    nav = nav[nav["nav"] > 0].reset_index(drop=True)
    print("  nav: removed", before - len(nav), "duplicate or invalid rows")
    nav["daily_return_pct"] = (nav.groupby("amfi_code")["nav"].pct_change() * 100).round(4)
    return nav


def clean_transactions(fund_codes):
    """Tidy text, real dates, valid amounts and types, known fund codes."""
    tx = strip_text(read_raw("08_investor_transactions.csv"))
    tx["transaction_date"] = pd.to_datetime(tx["transaction_date"])
    before = len(tx)
    valid_types = ["SIP", "Lumpsum", "Redemption"]
    keep = (tx["amount_inr"] > 0) & tx["transaction_type"].isin(valid_types) \
        & tx["amfi_code"].isin(fund_codes)
    tx = tx[keep]
    print("  transactions: removed", before - len(tx), "invalid rows")
    return tx.sort_values(["transaction_date", "investor_id"]).reset_index(drop=True)


def clean_performance():
    """Add the two flag columns the PDF asks for (flag, do not delete)."""
    perf = strip_text(read_raw("07_scheme_performance.csv"))
    perf["negative_sharpe_flag"] = perf["sharpe_ratio"] < 0
    perf["expense_ratio_ok"] = perf["expense_ratio_pct"].between(0.1, 2.5)
    return perf


def clean_simple(raw_name):
    """Strip spaces and turn every column with 'date' in its name into a date."""
    table = strip_text(read_raw(raw_name))
    for column in table.columns:
        if "date" in column:
            table[column] = pd.to_datetime(table[column])
    return table


def build_clean_files():
    """Create every clean CSV in data/processed."""
    PROCESSED.mkdir(parents=True, exist_ok=True)
    print("Cleaning files...")
    master = clean_simple("01_fund_master.csv")
    fund_codes = set(master["amfi_code"])

    outputs = {
        "clean_nav.csv": clean_nav(),
        "clean_transactions.csv": clean_transactions(fund_codes),
        "clean_performance.csv": clean_performance(),
    }
    for raw_name, clean_name in SIMPLE_FILES.items():
        outputs[clean_name] = clean_simple(raw_name)

    for name, table in outputs.items():
        table.to_csv(PROCESSED / name, index=False)
        print("  saved", name, table.shape)


def build_database():
    """Create bluestock_mf.db from schema.sql and load every table."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        try:
            DB_PATH.unlink()
        except PermissionError:
            raise SystemExit("The database file is open in another program or notebook. "
                             "Close it (Jupyter, Running tab, Shut down) and run again.")
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        print("Loading database...")
        for table_name, file_name in LOAD_PLAN:
            pd.read_csv(PROCESSED / file_name).to_sql(table_name, conn, if_exists="append", index=False)
            count = conn.execute("SELECT COUNT(*) FROM " + table_name).fetchone()[0]
            print("  ", table_name.ljust(24), count, "rows")
        conn.commit()
        broken = conn.execute("PRAGMA foreign_key_check").fetchall()
        print("Broken links between tables:", broken)
    finally:
        conn.close()


def main():
    try:
        build_clean_files()
        build_database()
    except FileNotFoundError as error:
        print("ETL stopped:", error)
        sys.exit(1)
    print("ETL finished.")


if __name__ == "__main__":
    main()
