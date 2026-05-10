"""
train_model.py
Credit Default & Churn Prediction — Full ML Pipeline
Models: Logistic Regression, Random Forest, XGBoost, LightGBM
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    RocCurveDisplay, precision_recall_curve, average_precision_score
)
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

import xgboost as xgb
import lightgbm as lgb
import shap
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

# ─────────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────────
DATA_DIR   = os.path.join(os.path.dirname(__file__), '../../data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../../outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

TARGET = 'default_flag'

# ─────────────────────────────────────────────────────────────────
# 1. LOAD & MERGE DATA
# ─────────────────────────────────────────────────────────────────
def load_data():
    customers = pd.read_csv(f'{DATA_DIR}/customers.csv')
    loans     = pd.read_csv(f'{DATA_DIR}/loans.csv')
    txns      = pd.read_csv(f'{DATA_DIR}/transactions.csv')

    # Aggregate transaction features per customer
    txns['transaction_date'] = pd.to_datetime(txns['transaction_date'])
    txn_features = txns.groupby('account_id').agg(
        txn_count         = ('transaction_id', 'count'),
        avg_txn_amount    = ('amount', 'mean'),
        total_debits      = ('amount', lambda x: x[x < 0].sum()),
        fraud_alerts_90d  = ('is_flagged', 'sum'),
        avg_fraud_score   = ('fraud_score', 'mean'),
    ).reset_index()

    df = (
        loans
        .merge(customers[['customer_id', 'credit_score', 'annual_income',
                           'gender', 'city', 'churn_flag']], on='customer_id', how='left')
    )

    return df


# ─────────────────────────────────────────────────────────────────
# 2. FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────────
def engineer_features(df):
    # Derived features
    df['monthly_income']         = df['annual_income'] / 12
    df['payment_to_income']      = df['monthly_payment'] / (df['monthly_income'] + 1)
    df['outstanding_pct']        = df['outstanding_balance'] / (df['principal_amount'] + 1)
    df['rate_risk']              = df['interest_rate'] * df['term_months']
    df['high_dti']               = (df['debt_to_income'] > 0.45).astype(int)
    df['low_credit']             = (df['credit_score'] < 620).astype(int)

    # Encode categoricals
    le = LabelEncoder()
    df['loan_type_enc']  = le.fit_transform(df['loan_type'].fillna('PERSONAL'))
    df['loan_status_enc'] = le.fit_transform(df['loan_status'].fillna('ACTIVE'))

    feature_cols = [
        'credit_score', 'annual_income', 'monthly_payment', 'outstanding_balance',
        'interest_rate', 'term_months', 'debt_to_income', 'days_past_due',
        'monthly_income', 'payment_to_income', 'outstanding_pct',
        'rate_risk', 'high_dti', 'low_credit',
        'loan_type_enc', 'loan_status_enc',
    ]

    # Handle nulls
    for col in feature_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df[feature_cols] = df[feature_cols].fillna(df[feature_cols].median())

    return df, feature_cols


# ─────────────────────────────────────────────────────────────────
# 3. TRAIN/TEST SPLIT
# ─────────────────────────────────────────────────────────────────
def split_data(df, feature_cols):
    X = df[feature_cols]
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"  Train: {X_train.shape} | Test: {X_test.shape}")
    print(f"  Default rate — Train: {y_train.mean():.2%} | Test: {y_test.mean():.2%}")
    return X_train, X_test, y_train, y_test


# ─────────────────────────────────────────────────────────────────
# 4. MODELS
# ─────────────────────────────────────────────────────────────────
def build_models():
    return {
        'Logistic Regression': Pipeline([
            ('scaler', StandardScaler()),
            ('clf',    LogisticRegression(max_iter=500, class_weight='balanced', random_state=42))
        ]),
        'Random Forest': RandomForestClassifier(
            n_estimators=300, max_depth=8, min_samples_leaf=10,
            class_weight='balanced', random_state=42, n_jobs=-1
        ),
        'XGBoost': xgb.XGBClassifier(
            n_estimators=300, max_depth=6, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            scale_pos_weight=3, use_label_encoder=False,
            eval_metric='auc', random_state=42
        ),
        'LightGBM': lgb.LGBMClassifier(
            n_estimators=300, num_leaves=31, learning_rate=0.05,
            class_weight='balanced', random_state=42, verbose=-1
        ),
    }


# ─────────────────────────────────────────────────────────────────
# 5. EVALUATE
# ─────────────────────────────────────────────────────────────────
def evaluate_all(models, X_train, X_test, y_train, y_test):
    results = {}
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    for idx, (name, model) in enumerate(models.items()):
        print(f"\n  Training: {name}")
        model.fit(X_train, y_train)

        y_pred  = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1]
        auc     = roc_auc_score(y_test, y_proba)
        ap      = average_precision_score(y_test, y_proba)

        print(f"    AUC-ROC: {auc:.4f}  |  Avg Precision: {ap:.4f}")
        print(classification_report(y_test, y_pred, digits=3))

        results[name] = {'model': model, 'auc': auc, 'avg_precision': ap}

        # ROC Curve
        RocCurveDisplay.from_predictions(y_test, y_proba, ax=axes[idx], name=name)
        axes[idx].set_title(f'{name} — AUC: {auc:.3f}')

    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/roc_curves.png', dpi=150, bbox_inches='tight')
    plt.close()
    return results


# ─────────────────────────────────────────────────────────────────
# 6. SHAP EXPLAINABILITY (Best model)
# ─────────────────────────────────────────────────────────────────
def explain_model(model, X_test, feature_cols):
    print("\n  Generating SHAP explanations...")
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)

    plt.figure(figsize=(10, 6))
    shap.summary_plot(shap_values, X_test, feature_names=feature_cols,
                      show=False, plot_type='bar')
    plt.title('Feature Importance (SHAP Values) — XGBoost', fontsize=13)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/shap_importance.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  Saved SHAP plot to {OUTPUT_DIR}/shap_importance.png")


# ─────────────────────────────────────────────────────────────────
# 7. SAVE BEST MODEL
# ─────────────────────────────────────────────────────────────────
def save_best_model(results):
    best_name  = max(results, key=lambda k: results[k]['auc'])
    best_model = results[best_name]['model']
    path       = f'{OUTPUT_DIR}/best_model_{best_name.replace(" ", "_").lower()}.pkl'
    joblib.dump(best_model, path)
    print(f"\n  ✅ Best model: {best_name} (AUC: {results[best_name]['auc']:.4f})")
    print(f"  💾 Saved to: {path}")
    return best_model, best_name


# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 60)
    print("  BANKING CREDIT DEFAULT — ML PIPELINE")
    print("=" * 60)

    print("\n[1/5] Loading data...")
    df = load_data()

    print("\n[2/5] Engineering features...")
    df, feature_cols = engineer_features(df)

    print("\n[3/5] Splitting data...")
    X_train, X_test, y_train, y_test = split_data(df, feature_cols)

    print("\n[4/5] Training & evaluating models...")
    models  = build_models()
    results = evaluate_all(models, X_train, X_test, y_train, y_test)

    print("\n[5/5] Saving model & explainability...")
    best_model, best_name = save_best_model(results)

    if 'XGBoost' in results:
        explain_model(results['XGBoost']['model'], X_test, feature_cols)

    print("\n🎉 Pipeline complete! Check /outputs for saved artefacts.")
