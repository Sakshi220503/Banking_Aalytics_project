-- ============================================================
-- FILE: 03_exploratory_queries.sql
-- Business Intelligence Queries for Banking Analytics
-- ============================================================


-- ═══════════════════════════════════════════════════════════
-- SECTION 1: CUSTOMER ANALYTICS
-- ═══════════════════════════════════════════════════════════

-- 1.1 Customer segmentation by credit score band
SELECT
    CASE
        WHEN credit_score >= 750 THEN 'Excellent (750–850)'
        WHEN credit_score >= 700 THEN 'Good (700–749)'
        WHEN credit_score >= 650 THEN 'Fair (650–699)'
        WHEN credit_score >= 580 THEN 'Poor (580–649)'
        ELSE 'Very Poor (<580)'
    END                          AS credit_band,
    COUNT(*)                     AS customer_count,
    ROUND(AVG(annual_income), 2) AS avg_income,
    ROUND(AVG(credit_score), 1)  AS avg_score,
    SUM(CASE WHEN churn_flag THEN 1 ELSE 0 END) AS churned_count,
    ROUND(100.0 * SUM(CASE WHEN churn_flag THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY avg_score DESC;


-- 1.2 Monthly new customer acquisition trend
SELECT
    DATE_TRUNC('month', join_date) AS month,
    COUNT(*)                        AS new_customers,
    SUM(COUNT(*)) OVER (ORDER BY DATE_TRUNC('month', join_date)) AS cumulative_customers
FROM customers
GROUP BY 1
ORDER BY 1;


-- 1.3 Top cities by customer value (AUM proxy)
SELECT
    c.city,
    COUNT(DISTINCT c.customer_id) AS customers,
    ROUND(SUM(a.balance), 2)      AS total_deposits,
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score
FROM customers c
JOIN accounts a ON c.customer_id = a.customer_id
WHERE a.is_active = TRUE
GROUP BY c.city
ORDER BY total_deposits DESC
LIMIT 10;


-- ═══════════════════════════════════════════════════════════
-- SECTION 2: TRANSACTION ANALYTICS
-- ═══════════════════════════════════════════════════════════

-- 2.1 Transaction volume and value by category
SELECT
    category,
    COUNT(*)                              AS txn_count,
    ROUND(SUM(ABS(amount)), 2)            AS total_value,
    ROUND(AVG(ABS(amount)), 2)            AS avg_txn_value,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
FROM transactions
WHERE transaction_type = 'DEBIT'
GROUP BY category
ORDER BY total_value DESC;


-- 2.2 Hourly fraud pattern analysis
SELECT
    EXTRACT(HOUR FROM transaction_date)   AS hour_of_day,
    COUNT(*)                              AS total_txns,
    SUM(CASE WHEN is_flagged THEN 1 ELSE 0 END) AS flagged_txns,
    ROUND(100.0 * SUM(CASE WHEN is_flagged THEN 1 ELSE 0 END) / COUNT(*), 3) AS fraud_rate_pct
FROM transactions
GROUP BY 1
ORDER BY fraud_rate_pct DESC;


-- 2.3 High-value suspicious transactions (>3 std deviations)
WITH stats AS (
    SELECT
        AVG(amount) AS mean_amount,
        STDDEV(amount) AS std_amount
    FROM transactions
    WHERE transaction_type = 'DEBIT'
)
SELECT
    t.transaction_id,
    t.account_id,
    t.transaction_date,
    t.amount,
    t.merchant_name,
    t.description,
    t.fraud_score,
    ROUND((t.amount - s.mean_amount) / s.std_amount, 2) AS z_score
FROM transactions t, stats s
WHERE t.transaction_type = 'DEBIT'
  AND ABS(t.amount - s.mean_amount) > 3 * s.std_amount
ORDER BY z_score DESC
LIMIT 20;


-- 2.4 Customer spending behaviour (RFM-style)
SELECT
    a.customer_id,
    COUNT(t.transaction_id)                                     AS frequency,
    MAX(t.transaction_date)                                     AS last_txn_date,
    CURRENT_DATE - MAX(t.transaction_date::DATE)                AS recency_days,
    ROUND(SUM(CASE WHEN t.transaction_type='DEBIT' THEN ABS(t.amount) ELSE 0 END), 2) AS monetary_spend
FROM transactions t
JOIN accounts a ON t.account_id = a.account_id
WHERE t.transaction_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY a.customer_id
ORDER BY monetary_spend DESC;


-- ═══════════════════════════════════════════════════════════
-- SECTION 3: LOAN / CREDIT RISK
-- ═══════════════════════════════════════════════════════════

-- 3.1 Loan portfolio summary by type
SELECT
    loan_type,
    COUNT(*)                                AS num_loans,
    ROUND(SUM(principal_amount), 2)         AS total_originated,
    ROUND(SUM(outstanding_balance), 2)      AS total_outstanding,
    ROUND(AVG(interest_rate) * 100, 2)      AS avg_rate_pct,
    SUM(CASE WHEN default_flag THEN 1 ELSE 0 END) AS defaults,
    ROUND(100.0 * SUM(CASE WHEN default_flag THEN 1 ELSE 0 END) / COUNT(*), 2) AS default_rate_pct
FROM loans
GROUP BY loan_type
ORDER BY total_originated DESC;


-- 3.2 Default risk by DTI bucket
SELECT
    CASE
        WHEN debt_to_income < 0.20  THEN '< 20%'
        WHEN debt_to_income < 0.36  THEN '20–35%'
        WHEN debt_to_income < 0.45  THEN '36–44%'
        WHEN debt_to_income < 0.55  THEN '45–54%'
        ELSE '>= 55%'
    END AS dti_band,
    COUNT(*) AS loans,
    ROUND(AVG(debt_to_income) * 100, 1) AS avg_dti_pct,
    ROUND(100.0 * SUM(CASE WHEN default_flag THEN 1 ELSE 0 END) / COUNT(*), 2) AS default_rate_pct
FROM loans
GROUP BY 1
ORDER BY avg_dti_pct;


-- 3.3 Delinquency ageing report
SELECT
    CASE
        WHEN days_past_due = 0         THEN 'Current'
        WHEN days_past_due BETWEEN 1 AND 30  THEN '1–30 DPD'
        WHEN days_past_due BETWEEN 31 AND 60 THEN '31–60 DPD'
        WHEN days_past_due BETWEEN 61 AND 90 THEN '61–90 DPD'
        ELSE '90+ DPD'
    END AS ageing_bucket,
    COUNT(*) AS num_loans,
    ROUND(SUM(outstanding_balance), 2) AS outstanding_gbp
FROM loans
WHERE loan_status IN ('ACTIVE', 'DELINQUENT')
GROUP BY 1
ORDER BY outstanding_gbp DESC;


-- 3.4 Early warning: customers with multiple risk signals
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.credit_score,
    l.loan_id,
    l.outstanding_balance,
    l.days_past_due,
    l.debt_to_income,
    COUNT(t.transaction_id) FILTER (WHERE t.is_flagged) AS flagged_txns_90d,
    comp.complaint_count
FROM customers c
JOIN loans l ON c.customer_id = l.customer_id
LEFT JOIN transactions t
    ON t.account_id IN (SELECT account_id FROM accounts WHERE customer_id = c.customer_id)
    AND t.transaction_date >= CURRENT_DATE - INTERVAL '90 days'
LEFT JOIN (
    SELECT customer_id, COUNT(*) AS complaint_count
    FROM complaints
    WHERE submitted_date >= CURRENT_DATE - INTERVAL '90 days'
    GROUP BY customer_id
) comp ON c.customer_id = comp.customer_id
WHERE l.loan_status = 'ACTIVE'
  AND (
    c.credit_score < 600
    OR l.days_past_due > 30
    OR l.debt_to_income > 0.45
  )
GROUP BY c.customer_id, c.first_name, c.last_name, c.credit_score,
         l.loan_id, l.outstanding_balance, l.days_past_due, l.debt_to_income, comp.complaint_count
ORDER BY l.days_past_due DESC, c.credit_score;


-- ═══════════════════════════════════════════════════════════
-- SECTION 4: VIEWS (Reusable)
-- ═══════════════════════════════════════════════════════════

-- 4.1 Customer 360 view
CREATE OR REPLACE VIEW vw_customer_360 AS
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS full_name,
    c.credit_score,
    c.annual_income,
    c.city,
    c.join_date,
    c.churn_flag,
    COUNT(DISTINCT a.account_id)            AS num_accounts,
    ROUND(SUM(a.balance), 2)                AS total_balance,
    COUNT(DISTINCT l.loan_id)               AS num_loans,
    ROUND(SUM(l.outstanding_balance), 2)    AS total_loan_balance,
    COUNT(DISTINCT comp.complaint_id)       AS total_complaints,
    MAX(comp.sentiment_score)               AS latest_sentiment
FROM customers c
LEFT JOIN accounts   a    ON c.customer_id = a.customer_id AND a.is_active
LEFT JOIN loans      l    ON c.customer_id = l.customer_id AND l.loan_status = 'ACTIVE'
LEFT JOIN complaints comp ON c.customer_id = comp.customer_id
GROUP BY c.customer_id, c.first_name, c.last_name, c.credit_score,
         c.annual_income, c.city, c.join_date, c.churn_flag;


-- 4.2 Monthly KPI dashboard view
CREATE OR REPLACE VIEW vw_monthly_kpis AS
SELECT
    DATE_TRUNC('month', t.transaction_date)  AS month,
    COUNT(DISTINCT a.customer_id)            AS active_customers,
    COUNT(t.transaction_id)                  AS total_txns,
    ROUND(SUM(ABS(t.amount)), 2)             AS txn_volume_gbp,
    SUM(CASE WHEN t.is_flagged THEN 1 ELSE 0 END) AS fraud_alerts,
    ROUND(100.0 * SUM(CASE WHEN t.is_flagged THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate
FROM transactions t
JOIN accounts a ON t.account_id = a.account_id
GROUP BY 1
ORDER BY 1;
