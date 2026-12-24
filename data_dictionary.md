# Data Dictionary

Bluestock Mutual Fund Analytics Capstone. Database: bluestock_mf.db (SQLite).

## dim_fund

- Source file: `01_fund_master.csv`
- Rows: 40

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | INTEGER | PK | Unique AMFI scheme code. Links every table to dim_fund. |
| fund_house | TEXT |  | Name of the asset management company (AMC). |
| scheme_name | TEXT |  | Full scheme name. |
| category | TEXT |  | Category label (Equity or Debt in the fund tables; Large Cap, Mid Cap and so on in the inflows table). |
| sub_category | TEXT |  | Sub-category such as Large Cap, Mid Cap, Small Cap, Liquid or Gilt. |
| plan | TEXT |  | Regular or Direct plan. |
| launch_date | TEXT |  | Date the fund was launched (YYYY-MM-DD). |
| benchmark | TEXT |  | Official benchmark index of the fund. |
| expense_ratio_pct | REAL |  | Yearly fee charged by the fund, in percent. |
| exit_load_pct | REAL |  | Penalty fee for withdrawing early, in percent. |
| min_sip_amount | INTEGER |  | Smallest SIP instalment, in rupees. |
| min_lumpsum_amount | INTEGER |  | Smallest one-time investment, in rupees. |
| fund_manager | TEXT |  | Name of the main fund manager. |
| risk_category | TEXT |  | SEBI risk level: Low, Moderate, Moderately High, High or Very High. |
| sebi_category_code | TEXT |  | Internal short code for the SEBI category. |

## fact_nav

- Source file: `02_nav_history.csv`
- Rows: 46,000

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | INTEGER | PK, FK | Unique AMFI scheme code. Links every table to dim_fund. |
| date | TEXT | PK | Date of the record (YYYY-MM-DD). |
| nav | REAL |  | Net asset value per unit, in rupees. |
| daily_return_pct | REAL |  | Percent change in NAV from the previous trading day. Empty on a fund's first day. |

## fact_transactions

- Source file: `08_investor_transactions.csv`
- Rows: 32,778

| Column | Type | Key | Description |
|---|---|---|---|
| tx_id | INTEGER | PK | Automatic transaction number created by the database. |
| investor_id | TEXT |  | Unique investor identifier (INV000001 to INV005000). |
| transaction_date | TEXT |  | Date of the transaction (YYYY-MM-DD). |
| amfi_code | INTEGER | FK | Unique AMFI scheme code. Links every table to dim_fund. |
| transaction_type | TEXT |  | SIP, Lumpsum or Redemption. |
| amount_inr | INTEGER |  | Transaction amount in rupees. |
| state | TEXT |  | Investor's state. |
| city | TEXT |  | Investor's city. |
| city_tier | TEXT |  | T30 (top 30 cities) or B30 (beyond top 30), as classified by AMFI. |
| age_group | TEXT |  | Investor age band: 18-25, 26-35, 36-45, 46-55 or 56+. |
| gender | TEXT |  | Male or Female. |
| annual_income_lakh | REAL |  | Investor's annual income, in lakh rupees. |
| payment_mode | TEXT |  | UPI, Net Banking, Mandate or Cheque. |
| kyc_status | TEXT |  | Verified or Pending. |

## fact_performance

- Source file: `07_scheme_performance.csv`
- Rows: 40

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | INTEGER | PK, FK | Unique AMFI scheme code. Links every table to dim_fund. |
| scheme_name | TEXT |  | Full scheme name. |
| fund_house | TEXT |  | Name of the asset management company (AMC). |
| category | TEXT |  | Category label (Equity or Debt in the fund tables; Large Cap, Mid Cap and so on in the inflows table). |
| plan | TEXT |  | Regular or Direct plan. |
| return_1yr_pct | REAL |  | 1-year absolute return, in percent. |
| return_3yr_pct | REAL |  | 3-year annualised return (CAGR), in percent. |
| return_5yr_pct | REAL |  | 5-year annualised return (CAGR), in percent. |
| benchmark_3yr_pct | REAL |  | 3-year annualised return of the benchmark index, in percent. |
| alpha | REAL |  | Return above the benchmark, as given in the source file. |
| beta | REAL |  | Sensitivity to the market (1.0 moves like the market). |
| sharpe_ratio | REAL |  | Return per unit of risk (higher is better). |
| sortino_ratio | REAL |  | Like Sharpe, but counts only downside risk. |
| std_dev_ann_pct | REAL |  | Annualised standard deviation of returns, in percent. |
| max_drawdown_pct | REAL |  | Worst peak-to-trough fall (a negative number), in percent. |
| aum_crore | INTEGER |  | Assets under management, in crore rupees. |
| expense_ratio_pct | REAL |  | Yearly fee charged by the fund, in percent. |
| morningstar_rating | INTEGER |  | Star rating from 1 to 5 (simulated in this dataset). |
| risk_grade | TEXT |  | Risk grade label given in the source file. |
| negative_sharpe_flag | INTEGER |  | 1 if the Sharpe ratio is negative, otherwise 0. Added during cleaning. |
| expense_ratio_ok | INTEGER |  | 1 if the expense ratio is between 0.1 and 2.5 percent, otherwise 0. Added during cleaning. |

## fact_portfolio

- Source file: `09_portfolio_holdings.csv`
- Rows: 322

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | INTEGER | FK | Unique AMFI scheme code. Links every table to dim_fund. |
| stock_symbol | TEXT |  | Stock ticker symbol. |
| stock_name | TEXT |  | Company name of the stock. |
| sector | TEXT |  | Sector of the stock. |
| weight_pct | REAL |  | Weight of the stock in the fund's portfolio, in percent. |
| market_value_cr | REAL |  | Market value of the holding, in crore rupees. |
| current_price_inr | REAL |  | Price of the stock, in rupees. |
| portfolio_date | TEXT |  | Date of the portfolio snapshot. |

## fact_aum

- Source file: `03_aum_by_fund_house.csv`
- Rows: 90

| Column | Type | Key | Description |
|---|---|---|---|
| date | TEXT |  | Date of the record (YYYY-MM-DD). |
| fund_house | TEXT |  | Name of the asset management company (AMC). |
| aum_lakh_crore | REAL |  | Assets under management, in lakh crore rupees. |
| aum_crore | INTEGER |  | Assets under management, in crore rupees. |
| num_schemes | INTEGER |  | Number of schemes run by the fund house. |

## fact_sip_industry

- Source file: `04_monthly_sip_inflows.csv`
- Rows: 48

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT | PK | Month in YYYY-MM format. |
| sip_inflow_crore | REAL |  | Total SIP inflow in the month, in crore rupees. |
| active_sip_accounts_crore | REAL |  | Active SIP accounts, in crore. |
| new_sip_accounts_lakh | REAL |  | New SIP registrations in the month, in lakh. |
| sip_aum_lakh_crore | REAL |  | SIP assets under management, in lakh crore rupees. |
| yoy_growth_pct | REAL |  | Year-on-year growth of SIP inflow, in percent. Empty for 2022 (no earlier year). |

## fact_category_inflows

- Source file: `05_category_inflows.csv`
- Rows: 144

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT |  | Month in YYYY-MM format. |
| category | TEXT |  | Category label (Equity or Debt in the fund tables; Large Cap, Mid Cap and so on in the inflows table). |
| net_inflow_crore | REAL |  | Net inflow into the category in the month, in crore rupees. |

## fact_folio_count

- Source file: `06_industry_folio_count.csv`
- Rows: 21

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT | PK | Month in YYYY-MM format. |
| total_folios_crore | REAL |  | Total mutual fund folios, in crore. |
| equity_folios_crore | REAL |  | Equity folios, in crore. |
| debt_folios_crore | REAL |  | Debt folios, in crore. |
| hybrid_folios_crore | REAL |  | Hybrid folios, in crore. |
| others_folios_crore | REAL |  | Other folios, in crore. |

## fact_benchmark

- Source file: `10_benchmark_indices.csv`
- Rows: 8,050

| Column | Type | Key | Description |
|---|---|---|---|
| date | TEXT |  | Date of the record (YYYY-MM-DD). |
| index_name | TEXT |  | Name of the market index. |
| close_value | REAL |  | Closing value of the index on that date. |
