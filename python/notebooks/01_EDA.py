"""
01_EDA.py  →  Run as: jupyter nbconvert --to notebook --execute 01_EDA.py
Or paste into a Jupyter notebook cell by cell.

Exploratory Data Analysis — Banking Analytics Dataset
"""

# %% [markdown]
# # 🏦 Banking Analytics — Exploratory Data Analysis
# **Goal:** Understand the dataset, find patterns, and prepare for ML modelling
#
# **Sections:**
# 1. Data Loading & Overview
# 2. Customer Demographics
# 3. Transaction Patterns
# 4. Credit Risk Analysis
# 5. Churn Analysis
# 6. Correlation & Feature Relationships

# %% Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')
import os
os.makedirs('outputs', exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('husl')
pd.set_option('display.float_format', '{:.2f}'.format)

DATA_DIR = 'data'
# %% ─── 1. LOAD DATA ─────────────────────────────────────────────
customers    = pd.read_csv(f'{DATA_DIR}/customers.csv', parse_dates=['join_date', 'date_of_birth'])
accounts     = pd.read_csv(f'{DATA_DIR}/accounts.csv', parse_dates=['opened_date'])
transactions = pd.read_csv(f'{DATA_DIR}/transactions.csv', parse_dates=['transaction_date'])
loans        = pd.read_csv(f'{DATA_DIR}/loans.csv', parse_dates=['start_date'])
complaints   = pd.read_csv(f'{DATA_DIR}/complaints.csv', parse_dates=['submitted_date'])

print("Dataset shapes:")
for name, df in [('customers', customers), ('accounts', accounts),
                  ('transactions', transactions), ('loans', loans), ('complaints', complaints)]:
    print(f"  {name:<15} {df.shape[0]:>7,} rows × {df.shape[1]:>2} cols")

# %% ─── 2. CUSTOMER DEMOGRAPHICS ─────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle('Customer Demographics Overview', fontsize=14, fontweight='bold')

# Credit Score Distribution
axes[0,0].hist(customers['credit_score'], bins=30, color='steelblue', edgecolor='white', linewidth=0.5)
axes[0,0].axvline(customers['credit_score'].mean(), color='red', linestyle='--', label=f"Mean: {customers['credit_score'].mean():.0f}")
axes[0,0].set_title('Credit Score Distribution')
axes[0,0].set_xlabel('Credit Score')
axes[0,0].legend()

# Income Distribution (log scale)
axes[0,1].hist(np.log1p(customers['annual_income']), bins=30, color='forestgreen', edgecolor='white')
axes[0,1].set_title('Annual Income Distribution (log scale)')
axes[0,1].set_xlabel('log(Annual Income)')

# Churn by City
churn_city = customers.groupby('city')['churn_flag'].mean().sort_values(ascending=False)
axes[0,2].barh(churn_city.index, churn_city.values * 100, color='tomato')
axes[0,2].set_title('Churn Rate by City')
axes[0,2].set_xlabel('Churn Rate (%)')

# Customers by occupation
occ_counts = customers['occupation'].value_counts().head(10)
axes[1,0].barh(occ_counts.index, occ_counts.values, color='mediumpurple')
axes[1,0].set_title('Top 10 Customer Occupations')

# Credit Score by Churn
churned     = customers[customers['churn_flag']]['credit_score']
not_churned = customers[~customers['churn_flag']]['credit_score']
axes[1,1].hist(churned,     bins=25, alpha=0.6, label='Churned',      color='red')
axes[1,1].hist(not_churned, bins=25, alpha=0.6, label='Not Churned',  color='blue')
axes[1,1].set_title('Credit Score: Churned vs Retained')
axes[1,1].legend()

# Monthly Acquisition
monthly_acq = customers.set_index('join_date').resample('ME').size()
axes[1,2].plot(monthly_acq.index, monthly_acq.values, color='darkorange', linewidth=2)
axes[1,2].fill_between(monthly_acq.index, monthly_acq.values, alpha=0.3, color='darkorange')
axes[1,2].set_title('Monthly Customer Acquisition')
axes[1,2].set_xlabel('Month')

plt.tight_layout()
plt.savefig('outputs/01_customer_demographics.png', dpi=150, bbox_inches='tight')
plt.show()

# %% ─── 3. TRANSACTION PATTERNS ──────────────────────────────────
transactions['hour']         = transactions['transaction_date'].dt.hour
transactions['day_of_week']  = transactions['transaction_date'].dt.day_name()
transactions['month']        = transactions['transaction_date'].dt.to_period('M')
transactions['abs_amount']   = transactions['amount'].abs()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Transaction Pattern Analysis', fontsize=14, fontweight='bold')

# Volume by hour
hourly = transactions.groupby('hour').agg(
    count=('transaction_id', 'count'),
    fraud_count=('is_flagged', 'sum')
).reset_index()
ax2 = axes[0,0].twinx()
axes[0,0].bar(hourly['hour'], hourly['count'], color='steelblue', alpha=0.7, label='Total Txns')
ax2.plot(hourly['hour'], hourly['fraud_count'], color='red', linewidth=2, marker='o', markersize=4, label='Fraud')
axes[0,0].set_title('Transaction Volume & Fraud by Hour')
axes[0,0].set_xlabel('Hour of Day')
axes[0,0].legend(loc='upper left')

# Spend by category
cat_spend = transactions[transactions['amount'] < 0].groupby('category')['abs_amount'].sum().sort_values(ascending=False)
axes[0,1].barh(cat_spend.index, cat_spend.values / 1e6, color='coral')
axes[0,1].set_title('Total Spend by Category (£M)')
axes[0,1].set_xlabel('£ Millions')

# Fraud rate by channel
channel_fraud = transactions.groupby('channel').agg(
    total=('transaction_id', 'count'),
    frauds=('is_flagged', 'sum')
).assign(fraud_rate=lambda x: x['frauds'] / x['total'] * 100)
axes[1,0].bar(channel_fraud.index, channel_fraud['fraud_rate'], color='salmon')
axes[1,0].set_title('Fraud Rate by Channel (%)')
axes[1,0].set_ylabel('Fraud Rate (%)')

# Monthly volume trend
monthly_vol = transactions.groupby('month')['abs_amount'].sum()
axes[1,1].plot(monthly_vol.index.astype(str), monthly_vol.values / 1e6, marker='o', color='green', linewidth=2)
axes[1,1].set_title('Monthly Transaction Volume (£M)')
axes[1,1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('outputs/02_transaction_patterns.png', dpi=150, bbox_inches='tight')
plt.show()

# %% ─── 4. CREDIT RISK ────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Credit Risk Analysis', fontsize=14, fontweight='bold')

# Default rate by DTI bucket
loans['dti_band'] = pd.cut(
    loans['debt_to_income'],
    bins=[0, 0.20, 0.36, 0.45, 0.55, 1.0],
    labels=['< 20%', '20–35%', '36–44%', '45–54%', '≥ 55%']
)
dti_default = loans.groupby('dti_band', observed=True)['default_flag'].mean() * 100
axes[0,0].bar(dti_default.index, dti_default.values, color=['green','yellowgreen','yellow','orange','red'])
axes[0,0].set_title('Default Rate by DTI Band')
axes[0,0].set_ylabel('Default Rate (%)')

# Default rate by credit score band
loans_cust = loans.merge(customers[['customer_id','credit_score']], on='customer_id', how='left')
loans_cust['score_band'] = pd.cut(
    loans_cust['credit_score'],
    bins=[300, 579, 649, 699, 749, 850],
    labels=['Very Poor', 'Poor', 'Fair', 'Good', 'Excellent']
)
score_default = loans_cust.groupby('score_band', observed=True)['default_flag'].mean() * 100
axes[0,1].bar(score_default.index, score_default.values,
              color=['red','tomato','orange','yellowgreen','green'])
axes[0,1].set_title('Default Rate by Credit Score Band')
axes[0,1].set_ylabel('Default Rate (%)')

# Loan portfolio by type
portfolio = loans.groupby('loan_type')['principal_amount'].sum() / 1e6
axes[1,0].pie(portfolio.values, labels=portfolio.index, autopct='%1.1f%%', startangle=90)
axes[1,0].set_title('Loan Portfolio Composition')

# Days past due distribution
axes[1,1].hist(loans[loans['days_past_due'] > 0]['days_past_due'],
               bins=30, color='crimson', edgecolor='white')
axes[1,1].set_title('Days Past Due Distribution (Delinquent Only)')
axes[1,1].set_xlabel('Days Past Due')

plt.tight_layout()
plt.savefig('outputs/03_credit_risk.png', dpi=150, bbox_inches='tight')
plt.show()

# %% ─── 5. SUMMARY STATS ─────────────────────────────────────────
print("\n" + "="*55)
print("  📊 KEY BUSINESS METRICS SUMMARY")
print("="*55)
print(f"  Total Customers:     {len(customers):>8,}")
print(f"  Churn Rate:          {customers['churn_flag'].mean():>8.1%}")
print(f"  Avg Credit Score:    {customers['credit_score'].mean():>8.0f}")
print(f"  Median Income:       £{customers['annual_income'].median():>8,.0f}")
print(f"\n  Total Loans:         {len(loans):>8,}")
print(f"  Default Rate:        {loans['default_flag'].mean():>8.1%}")
print(f"  Avg DTI:             {loans['debt_to_income'].mean():>8.1%}")
print(f"\n  Total Transactions:  {len(transactions):>8,}")
print(f"  Fraud Rate:          {transactions['is_flagged'].mean():>8.3%}")
print(f"  Avg Txn Size:        £{transactions['abs_amount'].mean():>8.2f}")
print(f"\n  Total Complaints:    {len(complaints):>8,}")
print(f"  Neg. Sentiment:      {(complaints['sentiment_label']=='NEGATIVE').mean():>8.1%}")
print(f"  Resolution Rate:     {complaints['resolved'].mean():>8.1%}")

# %% Correlation heatmap
loan_features = loans_cust[[
    'principal_amount', 'interest_rate', 'term_months', 'monthly_payment',
    'debt_to_income', 'days_past_due', 'credit_score', 'default_flag'
]].dropna()

plt.figure(figsize=(10, 8))
corr = loan_features.corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='RdYlGn_r',
            center=0, linewidths=0.5, cbar_kws={'shrink': 0.8})
plt.title('Feature Correlation Matrix — Loan & Credit Data', fontsize=13, pad=15)
plt.tight_layout()
plt.savefig('outputs/04_correlation_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()

print("\n✅ EDA complete. Plots saved to /outputs/")
