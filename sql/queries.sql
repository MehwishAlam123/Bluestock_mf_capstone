-- Q1. Top 5 funds by AUM
SELECT d.scheme_name, d.fund_house, p.aum_crore
FROM fact_performance p
JOIN dim_fund d ON d.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- Q2. Average NAV per month (SBI Bluechip Regular, last 6 months)
SELECT substr(date, 1, 7) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
WHERE amfi_code = 119551
GROUP BY month
ORDER BY month DESC
LIMIT 6;

-- Q3. SIP inflow year-on-year growth (latest 6 months)
SELECT cur.month,
       cur.sip_inflow_crore,
       prev.sip_inflow_crore AS same_month_last_year,
       ROUND((cur.sip_inflow_crore - prev.sip_inflow_crore) * 100.0
             / prev.sip_inflow_crore, 2) AS yoy_pct,
       cur.yoy_growth_pct AS yoy_in_file
FROM fact_sip_industry cur
JOIN fact_sip_industry prev
  ON prev.month = strftime('%Y-%m', cur.month || '-01', '-1 year')
ORDER BY cur.month DESC
LIMIT 6;

-- Q4. Transactions by state
SELECT state,
       COUNT(*) AS transactions,
       SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- Q5. Funds with expense ratio below 1%
SELECT scheme_name, plan, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct;

-- Q6. Transaction type split (SIP vs Lumpsum vs Redemption)
SELECT transaction_type,
       COUNT(*) AS transactions,
       SUM(amount_inr) AS total_amount_inr,
       ROUND(AVG(amount_inr)) AS avg_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- Q7. Average SIP amount by age group
SELECT age_group,
       COUNT(*) AS sip_transactions,
       ROUND(AVG(amount_inr)) AS avg_sip_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY age_group
ORDER BY age_group;

-- Q8. Average 3-year return and Sharpe by sub-category
SELECT d.sub_category,
       COUNT(*) AS funds,
       ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return_pct,
       ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe
FROM fact_performance p
JOIN dim_fund d ON d.amfi_code = p.amfi_code
GROUP BY d.sub_category
ORDER BY avg_3yr_return_pct DESC;

-- Q9. Top 5 most widely held stocks
SELECT stock_name,
       sector,
       COUNT(DISTINCT amfi_code) AS funds_holding,
       ROUND(SUM(weight_pct), 2) AS total_weight_pct
FROM fact_portfolio
GROUP BY stock_name, sector
ORDER BY funds_holding DESC, total_weight_pct DESC
LIMIT 5;

-- Q10. AUM of each fund house in the latest quarter
SELECT fund_house, aum_lakh_crore, num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC;

