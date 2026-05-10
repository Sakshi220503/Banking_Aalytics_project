# 📖 Data Dictionary
## Banking Analytics & Risk Intelligence Platform

---

## Table: `customers`

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| customer_id | INT | Unique customer identifier (PK) | 1001 |
| first_name | VARCHAR | Customer first name | "James" |
| last_name | VARCHAR | Customer last name | "Morrison" |
| email | VARCHAR | Email address (unique) | j.morrison@email.com |
| date_of_birth | DATE | Date of birth | 1985-04-12 |
| gender | VARCHAR | Male / Female / Non-binary | "Male" |
| occupation | VARCHAR | Job title / type | "Software Engineer" |
| annual_income | DECIMAL | Gross annual income in GBP | 52000.00 |
| credit_score | INT | Credit bureau score (300–850) | 720 |
| city | VARCHAR | UK city of residence | "London" |
| join_date | DATE | Date account was opened | 2021-03-15 |
| is_active | BOOL | Whether customer is currently active | TRUE |
| churn_flag | BOOL | Whether customer has churned | FALSE |

**Business Notes:**
- Credit scores follow standard UK bands: Excellent (750+), Good (700–749), Fair (650–699), Poor (580–649)
- Churn defined as account closure or 6+ months inactivity with zero balance

---

## Table: `accounts`

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| account_id | INT | Unique account ID (PK) | 5001 |
| customer_id | INT | FK to customers | 1001 |
| account_type | VARCHAR | CURRENT / SAVINGS / ISA / BUSINESS | "CURRENT" |
| account_number | VARCHAR | 8-digit account number | "12345678" |
| sort_code | VARCHAR | UK sort code XX-XX-XX | "20-00-00" |
| balance | DECIMAL | Current account balance (GBP) | 3450.00 |
| currency | VARCHAR | ISO currency code | "GBP" |
| opened_date | DATE | When account was opened | 2021-03-15 |
| closed_date | DATE | When account was closed (NULL if open) | NULL |
| is_active | BOOL | Account status | TRUE |
| overdraft_limit | DECIMAL | Approved overdraft facility (GBP) | 1000.00 |
| interest_rate | DECIMAL | Annual interest rate (decimal) | 0.0450 |

---

## Table: `transactions`

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| transaction_id | INT | Unique transaction ID (PK) | 10001 |
| account_id | INT | FK to accounts | 5001 |
| transaction_date | TIMESTAMP | Date and time of transaction | 2024-01-15 14:32:00 |
| amount | DECIMAL | Amount — negative = debit, positive = credit | -45.60 |
| transaction_type | VARCHAR | DEBIT / CREDIT / TRANSFER / ATM / ONLINE / POS | "POS" |
| category | VARCHAR | Merchant category | "GROCERIES" |
| merchant_name | VARCHAR | Merchant name | "Tesco" |
| description | TEXT | Transaction description | "TESCO EXTRA LONDON" |
| is_flagged | BOOL | Fraud flag (rule/ML-based) | FALSE |
| fraud_score | DECIMAL | ML fraud probability (0–1) | 0.0234 |
| channel | VARCHAR | MOBILE / ONLINE / BRANCH / ATM / CARD | "CARD" |
| location_city | VARCHAR | City where transaction occurred | "London" |
| location_country | VARCHAR | Country | "United Kingdom" |

**Business Notes:**
- `fraud_score` > 0.7 triggers automatic review
- Negative `amount` = money leaving account; positive = money entering
- `is_flagged` combines rule-based and ML signals

---

## Table: `loans`

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| loan_id | INT | Unique loan ID (PK) | 3001 |
| customer_id | INT | FK to customers | 1001 |
| loan_type | VARCHAR | PERSONAL / MORTGAGE / AUTO / BUSINESS / STUDENT | "MORTGAGE" |
| principal_amount | DECIMAL | Original loan amount (GBP) | 250000.00 |
| outstanding_balance | DECIMAL | Remaining balance (GBP) | 210000.00 |
| interest_rate | DECIMAL | Annual interest rate (decimal) | 0.0425 |
| term_months | INT | Loan term in months | 300 |
| monthly_payment | DECIMAL | Fixed monthly repayment (GBP) | 1245.00 |
| start_date | DATE | Loan start date | 2020-06-01 |
| end_date | DATE | Expected payoff date | 2045-06-01 |
| loan_status | VARCHAR | ACTIVE / PAID_OFF / DEFAULTED / DELINQUENT / CLOSED | "ACTIVE" |
| debt_to_income | DECIMAL | DTI ratio at origination (decimal) | 0.38 |
| ltv_ratio | DECIMAL | Loan-to-value ratio — mortgages only (decimal) | 0.75 |
| default_flag | BOOL | Whether loan has defaulted | FALSE |
| days_past_due | INT | Number of days payment is overdue | 0 |

**Business Notes:**
- DTI > 0.45 is considered high risk per FCA guidelines
- LTV > 0.85 requires PMI (Private Mortgage Insurance)
- Default = 90+ days past due

---

## Table: `complaints`

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| complaint_id | INT | Unique complaint ID (PK) | 7001 |
| customer_id | INT | FK to customers | 1001 |
| submitted_date | TIMESTAMP | When complaint was submitted | 2024-02-10 09:15:00 |
| channel | VARCHAR | EMAIL / PHONE / APP / BRANCH / WEB | "APP" |
| category | VARCHAR | FRAUD / SERVICE / FEES / TECHNICAL / OTHER | "FRAUD" |
| complaint_text | TEXT | Full complaint text (used for NLP) | "Unauthorised charge appeared..." |
| sentiment_score | DECIMAL | NLP sentiment (-1 = very negative, +1 = very positive) | -0.82 |
| sentiment_label | VARCHAR | POSITIVE / NEUTRAL / NEGATIVE | "NEGATIVE" |
| resolved | BOOL | Whether complaint has been resolved | TRUE |
| resolution_days | INT | Days taken to resolve | 5 |
| severity | VARCHAR | LOW / MEDIUM / HIGH / CRITICAL | "HIGH" |

---

## Key Business Metrics

| Metric | Definition | Target |
|--------|-----------|--------|
| **Churn Rate** | % customers who close accounts per month | < 2% |
| **Default Rate** | % active loans that default | < 5% |
| **Fraud Rate** | % transactions flagged as fraudulent | < 0.5% |
| **NPS Proxy** | % positive complaints of total | > 30% |
| **Resolution Time** | Avg days to resolve complaint | < 7 days |
| **DTI Threshold** | Maximum DTI for new loan approval | 45% |
| **LTV Threshold** | Maximum LTV for mortgage without PMI | 85% |
