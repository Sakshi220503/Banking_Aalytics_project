-- ============================================================
-- FILE: 01_schema.sql
-- Banking Analytics Database Schema
-- Compatible with: PostgreSQL 14+ / MySQL 8+ / SQL Server 2019+
-- ============================================================

-- Drop existing tables (safe teardown for dev)
DROP TABLE IF EXISTS loan_payments CASCADE;
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS loans CASCADE;
DROP TABLE IF EXISTS accounts CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS complaints CASCADE;

-- ─────────────────────────────────────────────
-- CUSTOMERS
-- ─────────────────────────────────────────────
CREATE TABLE customers (
    customer_id       SERIAL PRIMARY KEY,
    first_name        VARCHAR(50)     NOT NULL,
    last_name         VARCHAR(50)     NOT NULL,
    email             VARCHAR(100)    UNIQUE,
    date_of_birth     DATE,
    gender            VARCHAR(10),
    occupation        VARCHAR(100),
    annual_income     DECIMAL(12, 2),
    credit_score      INT             CHECK (credit_score BETWEEN 300 AND 850),
    city              VARCHAR(50),
    country           VARCHAR(50)     DEFAULT 'United Kingdom',
    join_date         DATE            DEFAULT CURRENT_DATE,
    is_active         BOOLEAN         DEFAULT TRUE,
    churn_flag        BOOLEAN         DEFAULT FALSE,
    created_at        TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- ACCOUNTS
-- ─────────────────────────────────────────────
CREATE TABLE accounts (
    account_id        SERIAL PRIMARY KEY,
    customer_id       INT             NOT NULL REFERENCES customers(customer_id),
    account_type      VARCHAR(20)     NOT NULL CHECK (account_type IN ('CURRENT', 'SAVINGS', 'ISA', 'BUSINESS')),
    account_number    VARCHAR(20)     UNIQUE NOT NULL,
    sort_code         VARCHAR(8),
    balance           DECIMAL(15, 2)  DEFAULT 0.00,
    currency          VARCHAR(3)      DEFAULT 'GBP',
    opened_date       DATE,
    closed_date       DATE,
    is_active         BOOLEAN         DEFAULT TRUE,
    overdraft_limit   DECIMAL(10, 2)  DEFAULT 0.00,
    interest_rate     DECIMAL(5, 4)
);

-- ─────────────────────────────────────────────
-- TRANSACTIONS
-- ─────────────────────────────────────────────
CREATE TABLE transactions (
    transaction_id    SERIAL PRIMARY KEY,
    account_id        INT             NOT NULL REFERENCES accounts(account_id),
    transaction_date  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount            DECIMAL(12, 2)  NOT NULL,
    transaction_type  VARCHAR(20)     NOT NULL CHECK (transaction_type IN ('DEBIT', 'CREDIT', 'TRANSFER', 'ATM', 'ONLINE', 'POS')),
    category          VARCHAR(50),    -- e.g. GROCERIES, UTILITIES, SALARY
    merchant_name     VARCHAR(100),
    description       TEXT,
    balance_after     DECIMAL(15, 2),
    is_flagged        BOOLEAN         DEFAULT FALSE,
    fraud_score       DECIMAL(5, 4),  -- ML model output (0-1)
    channel           VARCHAR(20)     CHECK (channel IN ('MOBILE', 'ONLINE', 'BRANCH', 'ATM', 'CARD')),
    location_city     VARCHAR(50),
    location_country  VARCHAR(50)
);

-- ─────────────────────────────────────────────
-- LOANS
-- ─────────────────────────────────────────────
CREATE TABLE loans (
    loan_id           SERIAL PRIMARY KEY,
    customer_id       INT             NOT NULL REFERENCES customers(customer_id),
    loan_type         VARCHAR(30)     NOT NULL CHECK (loan_type IN ('PERSONAL', 'MORTGAGE', 'AUTO', 'BUSINESS', 'STUDENT')),
    principal_amount  DECIMAL(12, 2)  NOT NULL,
    outstanding_balance DECIMAL(12, 2),
    interest_rate     DECIMAL(5, 4)   NOT NULL,
    term_months       INT             NOT NULL,
    monthly_payment   DECIMAL(10, 2),
    start_date        DATE,
    end_date          DATE,
    loan_status       VARCHAR(20)     DEFAULT 'ACTIVE' CHECK (loan_status IN ('ACTIVE', 'PAID_OFF', 'DEFAULTED', 'DELINQUENT', 'CLOSED')),
    debt_to_income    DECIMAL(5, 4),  -- DTI ratio at origination
    ltv_ratio         DECIMAL(5, 4),  -- Loan-to-value (for mortgages)
    default_flag      BOOLEAN         DEFAULT FALSE,
    days_past_due     INT             DEFAULT 0
);

-- ─────────────────────────────────────────────
-- LOAN PAYMENTS
-- ─────────────────────────────────────────────
CREATE TABLE loan_payments (
    payment_id        SERIAL PRIMARY KEY,
    loan_id           INT             NOT NULL REFERENCES loans(loan_id),
    payment_date      DATE            NOT NULL,
    amount_paid       DECIMAL(10, 2)  NOT NULL,
    principal_paid    DECIMAL(10, 2),
    interest_paid     DECIMAL(10, 2),
    payment_status    VARCHAR(20)     DEFAULT 'ON_TIME' CHECK (payment_status IN ('ON_TIME', 'LATE', 'MISSED', 'PARTIAL'))
);

-- ─────────────────────────────────────────────
-- CUSTOMER COMPLAINTS (used for NLP)
-- ─────────────────────────────────────────────
CREATE TABLE complaints (
    complaint_id      SERIAL PRIMARY KEY,
    customer_id       INT             NOT NULL REFERENCES customers(customer_id),
    submitted_date    TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    channel           VARCHAR(20)     CHECK (channel IN ('EMAIL', 'PHONE', 'APP', 'BRANCH', 'WEB')),
    category          VARCHAR(50),    -- FRAUD, SERVICE, FEES, TECHNICAL, OTHER
    complaint_text    TEXT            NOT NULL,
    sentiment_score   DECIMAL(5, 4),  -- NLP output (-1 to 1)
    sentiment_label   VARCHAR(20),    -- POSITIVE, NEUTRAL, NEGATIVE
    resolved          BOOLEAN         DEFAULT FALSE,
    resolution_days   INT,
    severity          VARCHAR(10)     CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
);

-- ─────────────────────────────────────────────
-- INDEXES (Performance)
-- ─────────────────────────────────────────────
CREATE INDEX idx_transactions_account   ON transactions(account_id);
CREATE INDEX idx_transactions_date      ON transactions(transaction_date);
CREATE INDEX idx_transactions_fraud     ON transactions(is_flagged) WHERE is_flagged = TRUE;
CREATE INDEX idx_loans_customer         ON loans(customer_id);
CREATE INDEX idx_loans_status           ON loans(loan_status);
CREATE INDEX idx_customers_credit_score ON customers(credit_score);
CREATE INDEX idx_complaints_customer    ON complaints(customer_id);
CREATE INDEX idx_complaints_sentiment   ON complaints(sentiment_label);
