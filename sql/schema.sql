CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code           INTEGER PRIMARY KEY,
    fund_house          TEXT NOT NULL,
    scheme_name         TEXT NOT NULL,
    category            TEXT,
    sub_category        TEXT,
    plan                TEXT,
    launch_date         TEXT,
    benchmark           TEXT,
    expense_ratio_pct   REAL,
    exit_load_pct       REAL,
    min_sip_amount      INTEGER,
    min_lumpsum_amount  INTEGER,
    fund_manager        TEXT,
    risk_category       TEXT,
    sebi_category_code  TEXT
);

CREATE TABLE IF NOT EXISTS fact_nav (
    amfi_code         INTEGER NOT NULL,
    date              TEXT NOT NULL,
    nav               REAL NOT NULL CHECK (nav > 0),
    daily_return_pct  REAL,
    PRIMARY KEY (amfi_code, date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    tx_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id         TEXT NOT NULL,
    transaction_date    TEXT NOT NULL,
    amfi_code           INTEGER NOT NULL,
    transaction_type    TEXT NOT NULL
                        CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr          INTEGER NOT NULL CHECK (amount_inr > 0),
    state               TEXT,
    city                TEXT,
    city_tier           TEXT,
    age_group           TEXT,
    gender              TEXT,
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_performance (
    amfi_code             INTEGER PRIMARY KEY,
    scheme_name           TEXT,
    fund_house            TEXT,
    category              TEXT,
    plan                  TEXT,
    return_1yr_pct        REAL,
    return_3yr_pct        REAL,
    return_5yr_pct        REAL,
    benchmark_3yr_pct     REAL,
    alpha                 REAL,
    beta                  REAL,
    sharpe_ratio          REAL,
    sortino_ratio         REAL,
    std_dev_ann_pct       REAL,
    max_drawdown_pct      REAL,
    aum_crore             INTEGER,
    expense_ratio_pct     REAL,
    morningstar_rating    INTEGER,
    risk_grade            TEXT,
    negative_sharpe_flag  INTEGER,
    expense_ratio_ok      INTEGER,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_portfolio (
    amfi_code          INTEGER NOT NULL,
    stock_symbol       TEXT,
    stock_name         TEXT,
    sector             TEXT,
    weight_pct         REAL,
    market_value_cr    REAL,
    current_price_inr  REAL,
    portfolio_date     TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_aum (
    date            TEXT NOT NULL,
    fund_house      TEXT NOT NULL,
    aum_lakh_crore  REAL,
    aum_crore       INTEGER,
    num_schemes     INTEGER
);

CREATE TABLE IF NOT EXISTS fact_sip_industry (
    month                      TEXT PRIMARY KEY,
    sip_inflow_crore           REAL,
    active_sip_accounts_crore  REAL,
    new_sip_accounts_lakh      REAL,
    sip_aum_lakh_crore         REAL,
    yoy_growth_pct             REAL
);

CREATE TABLE IF NOT EXISTS fact_category_inflows (
    month             TEXT NOT NULL,
    category          TEXT NOT NULL,
    net_inflow_crore  REAL
);

CREATE TABLE IF NOT EXISTS fact_folio_count (
    month                TEXT PRIMARY KEY,
    total_folios_crore   REAL,
    equity_folios_crore  REAL,
    debt_folios_crore    REAL,
    hybrid_folios_crore  REAL,
    others_folios_crore  REAL
);

CREATE TABLE IF NOT EXISTS fact_benchmark (
    date         TEXT NOT NULL,
    index_name   TEXT NOT NULL,
    close_value  REAL
);

CREATE INDEX IF NOT EXISTS idx_nav_date        ON fact_nav (date);
CREATE INDEX IF NOT EXISTS idx_tx_amfi_code    ON fact_transactions (amfi_code);
CREATE INDEX IF NOT EXISTS idx_tx_date         ON fact_transactions (transaction_date);
CREATE INDEX IF NOT EXISTS idx_tx_state        ON fact_transactions (state);
CREATE INDEX IF NOT EXISTS idx_portfolio_code  ON fact_portfolio (amfi_code);
CREATE INDEX IF NOT EXISTS idx_benchmark_date  ON fact_benchmark (date, index_name);
