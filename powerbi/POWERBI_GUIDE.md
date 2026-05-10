# 📊 Power BI Dashboard — Setup Guide
## Banking Analytics & Risk Intelligence Platform

---

## Prerequisites
- Power BI Desktop (free download: https://powerbi.microsoft.com/desktop)
- CSV files generated from `data/generate_data.py`

---

## Step 1: Load Data

1. Open **Power BI Desktop**
2. Click **Get Data → Text/CSV**
3. Import all 5 CSV files from the `/data/` folder:
   - `customers.csv`
   - `accounts.csv`
   - `transactions.csv`
   - `loans.csv`
   - `complaints.csv`

---

## Step 2: Data Model (Relationships)

In **Model View**, create these relationships:

| From Table | From Column | To Table | To Column | Cardinality |
|-----------|-------------|----------|-----------|-------------|
| accounts | customer_id | customers | customer_id | Many-to-One |
| transactions | account_id | accounts | account_id | Many-to-One |
| loans | customer_id | customers | customer_id | Many-to-One |
| complaints | customer_id | customers | customer_id | Many-to-One |

---

## Step 3: DAX Measures

In the **Report View**, create a new table called `_Measures` and add:

```dax
-- Total Customers
Total Customers = COUNTROWS(customers)

-- Active Customers
Active Customers = CALCULATE(COUNTROWS(customers), customers[is_active] = TRUE())

-- Churn Rate
Churn Rate % = DIVIDE(
    CALCULATE(COUNTROWS(customers), customers[churn_flag] = TRUE()),
    COUNTROWS(customers)
) * 100

-- Total Loan Portfolio (GBP)
Total Loan Portfolio = SUM(loans[principal_amount])

-- Default Rate
Default Rate % = DIVIDE(
    CALCULATE(COUNTROWS(loans), loans[default_flag] = TRUE()),
    COUNTROWS(loans)
) * 100

-- Total Transaction Volume
Total Txn Volume = SUM(transactions[amount])

-- Fraud Alert Count
Fraud Alerts = CALCULATE(COUNTROWS(transactions), transactions[is_flagged] = TRUE())

-- Fraud Rate
Fraud Rate % = DIVIDE([Fraud Alerts], COUNTROWS(transactions)) * 100

-- Average Credit Score
Avg Credit Score = AVERAGE(customers[credit_score])

-- Negative Complaint %
Negative Complaints % = DIVIDE(
    CALCULATE(COUNTROWS(complaints), complaints[sentiment_label] = "NEGATIVE"),
    COUNTROWS(complaints)
) * 100

-- MoM Transaction Growth
MoM Txn Growth % = 
VAR CurrentMonth = [Total Txn Volume]
VAR PrevMonth = CALCULATE([Total Txn Volume], DATEADD(transactions[transaction_date], -1, MONTH))
RETURN DIVIDE(CurrentMonth - PrevMonth, ABS(PrevMonth)) * 100
```

---

## Step 4: Dashboard Pages

### Page 1: Executive Overview
| Visual | Type | Fields |
|--------|------|--------|
| Total Customers | KPI Card | [Total Customers] |
| Churn Rate | KPI Card | [Churn Rate %] |
| Default Rate | KPI Card | [Default Rate %] |
| Fraud Rate | KPI Card | [Fraud Rate %] |
| Monthly Txn Volume | Line Chart | transaction_date (Month), [Total Txn Volume] |
| Customers by City | Filled Map | city, [Total Customers] |
| Credit Score Distribution | Histogram | credit_score |
| Loan Portfolio by Type | Donut Chart | loan_type, [Total Loan Portfolio] |

**Formatting tips:**
- Use **dark theme**: View → Themes → Solar
- Add company logo placeholder in top-left
- Set all KPI cards with **conditional formatting** (red if threshold exceeded)

---

### Page 2: Credit Risk
| Visual | Type | Fields |
|--------|------|--------|
| Default Rate by Loan Type | Clustered Bar | loan_type, [Default Rate %] |
| DTI vs Default | Scatter Chart | debt_to_income (X), default_flag (Y), loan_type (Legend) |
| Delinquency Ageing | Waterfall | days_past_due buckets (calculated column), count |
| High-Risk Customers | Table | customer_id, credit_score, debt_to_income, days_past_due |

**Calculated Column (add in loans table):**
```dax
DTI Band = 
SWITCH(TRUE(),
    loans[debt_to_income] < 0.20, "< 20%",
    loans[debt_to_income] < 0.36, "20–35%",
    loans[debt_to_income] < 0.45, "36–44%",
    loans[debt_to_income] < 0.55, "45–54%",
    ">= 55%"
)
```

---

### Page 3: Fraud & Transactions
| Visual | Type | Fields |
|--------|------|--------|
| Fraud Alerts Over Time | Area Chart | transaction_date (Day), [Fraud Alerts] |
| Fraud by Hour | Bar Chart | HOUR(transaction_date), [Fraud Alerts] |
| Top Flagged Merchants | Table | merchant_name, COUNT(is_flagged) |
| Transaction Channel Split | Pie Chart | channel, COUNT |
| Spend by Category | Treemap | category, SUM(amount) |

---

### Page 4: Customer Sentiment
| Visual | Type | Fields |
|--------|------|--------|
| Sentiment Split | Donut Chart | sentiment_label, COUNT |
| Complaints Over Time | Line | submitted_date (Month), COUNT |
| Sentiment by Category | 100% Stacked Bar | category, sentiment_label |
| Unresolved by Severity | Matrix | severity, resolved, COUNT |
| Word Cloud | Custom Visual | complaint_text (install from AppSource) |

> **Word Cloud**: Get from AppSource → Apps → Word Cloud visual

---

## Step 5: Slicers (Filters)

Add to every page:
- **Date slicer**: transaction_date / submitted_date (range)
- **City slicer**: customers[city] (dropdown)
- **Loan Type slicer**: loans[loan_type]
- **Customer Active slicer**: customers[is_active]

---

## Step 6: Publish

1. **File → Publish → Publish to Power BI**
2. Sign in with Microsoft 365 account
3. Select your workspace
4. Share dashboard link with stakeholders

---

## Pro Tips

- Use **bookmarks** to save filtered views (e.g., "High Risk Customers")
- Enable **Q&A visual** for natural language queries
- Schedule **automatic refresh** if connected to a live database
- Add **tooltips pages** for drill-through detail views
