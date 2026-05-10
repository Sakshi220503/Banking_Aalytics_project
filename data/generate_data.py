"""
generate_data.py
Generates realistic synthetic banking data and saves to CSV files.
Run: python data/generate_data.py
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import os

fake = Faker('en_GB')
np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
N_CUSTOMERS = 2000
N_ACCOUNTS  = 2800
N_LOANS     = 1200
N_TXNS      = 50000
N_COMPLAINTS = 500

print("🏦 Generating Banking Analytics Dataset...")

# ─────────────────────────────────────────────
# CUSTOMERS
# ─────────────────────────────────────────────
occupations = ['Software Engineer', 'Teacher', 'Nurse', 'Accountant', 'Manager',
               'Retail Worker', 'Self-Employed', 'Driver', 'Lawyer', 'Doctor',
               'Student', 'Retired', 'Marketing Exec', 'Civil Servant', 'Consultant']

cities = ['London', 'Manchester', 'Birmingham', 'Leeds', 'Glasgow',
          'Edinburgh', 'Bristol', 'Liverpool', 'Sheffield', 'Nottingham']

customers = []
for i in range(1, N_CUSTOMERS + 1):
    income = np.random.lognormal(10.8, 0.5)  # realistic UK income distribution
    credit_score = int(np.clip(np.random.normal(680, 80), 300, 850))
    churn = np.random.random() < 0.15  # 15% churn rate

    customers.append({
        'customer_id':    i,
        'first_name':     fake.first_name(),
        'last_name':      fake.last_name(),
        'email':          fake.email(),
        'date_of_birth':  fake.date_of_birth(minimum_age=18, maximum_age=75).strftime('%Y-%m-%d'),
        'gender':         random.choice(['Male', 'Female', 'Non-binary']),
        'occupation':     random.choice(occupations),
        'annual_income':  round(income, 2),
        'credit_score':   credit_score,
        'city':           random.choice(cities),
        'country':        'United Kingdom',
        'join_date':      fake.date_between(start_date='-5y', end_date='today').strftime('%Y-%m-%d'),
        'is_active':      not churn,
        'churn_flag':     churn,
    })

df_customers = pd.DataFrame(customers)
df_customers.to_csv(f'{OUTPUT_DIR}/customers.csv', index=False)
print(f"  ✅ Customers: {len(df_customers):,}")

# ─────────────────────────────────────────────
# ACCOUNTS
# ─────────────────────────────────────────────
account_types = ['CURRENT', 'SAVINGS', 'ISA', 'BUSINESS']
accounts = []
for i in range(1, N_ACCOUNTS + 1):
    cust_id = random.randint(1, N_CUSTOMERS)
    acc_type = random.choice(account_types)
    balance = max(0, np.random.lognormal(8.5, 1.2))

    accounts.append({
        'account_id':     i,
        'customer_id':    cust_id,
        'account_type':   acc_type,
        'account_number': fake.bban(),
        'sort_code':      f"{random.randint(10,99)}-{random.randint(10,99)}-{random.randint(10,99)}",
        'balance':        round(balance, 2),
        'currency':       'GBP',
        'opened_date':    fake.date_between(start_date='-5y', end_date='today').strftime('%Y-%m-%d'),
        'is_active':      random.random() > 0.05,
        'overdraft_limit': random.choice([0, 0, 500, 1000, 2000]),
        'interest_rate':  round(random.uniform(0.001, 0.05), 4),
    })

df_accounts = pd.DataFrame(accounts)
df_accounts.to_csv(f'{OUTPUT_DIR}/accounts.csv', index=False)
print(f"  ✅ Accounts: {len(df_accounts):,}")

# ─────────────────────────────────────────────
# TRANSACTIONS
# ─────────────────────────────────────────────
categories = ['GROCERIES', 'UTILITIES', 'SALARY', 'RENT', 'DINING',
              'TRANSPORT', 'SHOPPING', 'HEALTHCARE', 'ENTERTAINMENT', 'TRANSFER']

merchants = {
    'GROCERIES':     ['Tesco', 'Sainsbury\'s', 'ASDA', 'Waitrose', 'Morrisons'],
    'DINING':        ['McDonald\'s', 'Nando\'s', 'Pret a Manger', 'Wagamama', 'Pizza Express'],
    'TRANSPORT':     ['TfL', 'National Rail', 'Uber', 'Shell', 'BP'],
    'SHOPPING':      ['Amazon', 'ASOS', 'Marks & Spencer', 'John Lewis', 'Next'],
    'ENTERTAINMENT': ['Netflix', 'Spotify', 'Sky', 'Vue Cinema', 'Ticketmaster'],
    'UTILITIES':     ['British Gas', 'EDF Energy', 'Thames Water', 'Virgin Media'],
    'HEALTHCARE':    ['Boots', 'Superdrug', 'Lloyds Pharmacy', 'BUPA'],
    'SALARY':        ['Employer Direct Credit'],
    'RENT':          ['Landlord Transfer', 'Foxtons', 'Rightmove Lettings'],
    'TRANSFER':      ['Bank Transfer', 'Standing Order', 'Direct Debit'],
}

txns = []
for i in range(1, N_TXNS + 1):
    acc_id    = random.randint(1, N_ACCOUNTS)
    cat       = random.choice(categories)
    is_credit = cat in ['SALARY', 'TRANSFER'] and random.random() < 0.7
    txn_type  = 'CREDIT' if is_credit else random.choice(['DEBIT', 'POS', 'ATM', 'ONLINE'])
    amount    = round(abs(np.random.lognormal(3.5, 1.0)), 2)

    # Inject fraud pattern: late-night + high amount
    txn_date  = fake.date_time_between(start_date='-1y', end_date='now')
    is_fraud  = (txn_date.hour in range(23, 24) or txn_date.hour in range(0, 4)) and amount > 500
    is_fraud  = is_fraud or (random.random() < 0.005)  # base 0.5% fraud rate

    fraud_score = round(random.uniform(0.7, 1.0), 4) if is_fraud else round(random.uniform(0, 0.3), 4)

    txns.append({
        'transaction_id':   i,
        'account_id':       acc_id,
        'transaction_date': txn_date.strftime('%Y-%m-%d %H:%M:%S'),
        'amount':           amount if is_credit else -amount,
        'transaction_type': 'CREDIT' if is_credit else txn_type,
        'category':         cat,
        'merchant_name':    random.choice(merchants.get(cat, ['Unknown'])),
        'description':      f"{cat} - {fake.bs()[:40]}",
        'is_flagged':       is_fraud,
        'fraud_score':      fraud_score,
        'channel':          random.choice(['MOBILE', 'ONLINE', 'BRANCH', 'ATM', 'CARD']),
        'location_city':    random.choice(cities),
        'location_country': 'United Kingdom',
    })

df_txns = pd.DataFrame(txns)
df_txns.to_csv(f'{OUTPUT_DIR}/transactions.csv', index=False)
print(f"  ✅ Transactions: {len(df_txns):,}")

# ─────────────────────────────────────────────
# LOANS
# ─────────────────────────────────────────────
loan_types = ['PERSONAL', 'MORTGAGE', 'AUTO', 'BUSINESS', 'STUDENT']

def gen_loan(loan_id):
    cust_id    = random.randint(1, N_CUSTOMERS)
    l_type     = random.choice(loan_types)
    principal  = {
        'PERSONAL':  random.uniform(1000, 25000),
        'MORTGAGE':  random.uniform(80000, 500000),
        'AUTO':      random.uniform(5000, 40000),
        'BUSINESS':  random.uniform(10000, 200000),
        'STUDENT':   random.uniform(10000, 50000),
    }[l_type]

    rate      = random.uniform(0.03, 0.18)
    term      = random.choice([12, 24, 36, 60, 120, 240, 300])
    dti       = round(random.uniform(0.10, 0.65), 4)
    default   = dti > 0.45 and random.random() < 0.3  # higher DTI → more defaults

    return {
        'loan_id':            loan_id,
        'customer_id':        cust_id,
        'loan_type':          l_type,
        'principal_amount':   round(principal, 2),
        'outstanding_balance': round(principal * random.uniform(0.1, 1.0), 2),
        'interest_rate':      round(rate, 4),
        'term_months':        term,
        'monthly_payment':    round(principal * rate / 12, 2),
        'start_date':         fake.date_between(start_date='-4y', end_date='-1m').strftime('%Y-%m-%d'),
        'loan_status':        'DEFAULTED' if default else random.choice(['ACTIVE', 'ACTIVE', 'ACTIVE', 'DELINQUENT', 'PAID_OFF']),
        'debt_to_income':     dti,
        'ltv_ratio':          round(random.uniform(0.5, 0.95), 4) if l_type == 'MORTGAGE' else None,
        'default_flag':       default,
        'days_past_due':      random.randint(30, 180) if default else random.randint(0, 15),
    }

df_loans = pd.DataFrame([gen_loan(i) for i in range(1, N_LOANS + 1)])
df_loans.to_csv(f'{OUTPUT_DIR}/loans.csv', index=False)
print(f"  ✅ Loans: {len(df_loans):,}")

# ─────────────────────────────────────────────
# COMPLAINTS (for NLP)
# ─────────────────────────────────────────────
complaint_templates = {
    'NEGATIVE': [
        "I've been waiting over two weeks for my card to arrive and nobody has updated me. Absolutely terrible service.",
        "Unauthorised charge appeared on my account again. Third time this month. Do you even monitor accounts?",
        "Your app crashed during a payment and the money left my account but the payment didn't go through.",
        "Called customer service four times and still haven't resolved my issue. Very disappointed.",
        "Hidden fees keep appearing. I was never told about these charges when I opened the account.",
    ],
    'NEUTRAL': [
        "I would like to update my registered address on the account.",
        "Please send me a copy of my last 3 months bank statements for a mortgage application.",
        "Can you confirm the daily ATM withdrawal limit on my account?",
        "I need to set up a new standing order for my rent payments.",
        "Could you explain the interest calculation on my savings account?",
    ],
    'POSITIVE': [
        "Just wanted to say the new mobile app is excellent. So much easier to manage my finances!",
        "Your customer service agent Sarah was incredibly helpful in resolving my dispute quickly.",
        "Thank you for the quick fraud alert. You saved me from a large loss!",
        "The instant payment notifications are really useful. Keep up the great work.",
    ],
}

complaints = []
for i in range(1, N_COMPLAINTS + 1):
    sentiment = random.choices(['NEGATIVE', 'NEUTRAL', 'POSITIVE'], weights=[0.5, 0.3, 0.2])[0]
    score_map = {'NEGATIVE': random.uniform(-1, -0.2), 'NEUTRAL': random.uniform(-0.1, 0.1), 'POSITIVE': random.uniform(0.3, 1.0)}

    complaints.append({
        'complaint_id':    i,
        'customer_id':     random.randint(1, N_CUSTOMERS),
        'submitted_date':  fake.date_time_between(start_date='-1y', end_date='now').strftime('%Y-%m-%d %H:%M:%S'),
        'channel':         random.choice(['EMAIL', 'PHONE', 'APP', 'BRANCH', 'WEB']),
        'category':        random.choice(['FRAUD', 'SERVICE', 'FEES', 'TECHNICAL', 'OTHER']),
        'complaint_text':  random.choice(complaint_templates[sentiment]),
        'sentiment_score': round(score_map[sentiment], 4),
        'sentiment_label': sentiment,
        'resolved':        random.random() > 0.25,
        'resolution_days': random.randint(1, 30),
        'severity':        random.choice(['LOW', 'MEDIUM', 'MEDIUM', 'HIGH', 'CRITICAL']),
    })

df_complaints = pd.DataFrame(complaints)
df_complaints.to_csv(f'{OUTPUT_DIR}/complaints.csv', index=False)
print(f"  ✅ Complaints: {len(df_complaints):,}")

print("\n✅ All datasets generated in /data/")
print("   Run python data/generate_data.py to regenerate.")
