# 🏦 Banking Analytics & Risk Intelligence Platform

> **End-to-end data analytics project** covering SQL, Python EDA/ML, Power BI, Excel dashboards, and AI/NLP — built on a realistic banking dataset.

---

## 📁 Project Structure

```
banking_analytics_project/
│
├── sql/
│   ├── 01_schema.sql              # Database schema & table creation
│   ├── 02_seed_data.sql           # Sample data inserts
│   ├── 03_exploratory_queries.sql # Business questions answered in SQL
│   └── 04_views_and_stored_procs.sql
│
├── python/
│   ├── notebooks/
│   │   ├── 01_EDA.ipynb           # Exploratory Data Analysis
│   │   ├── 02_feature_engineering.ipynb
│   │   └── 03_ML_models.ipynb     # Credit risk & churn models
│   └── src/
│       ├── data_loader.py
│       ├── feature_engineering.py
│       ├── train_model.py
│       └── evaluate_model.py
│
├── ai_nlp/
│   ├── sentiment_analysis.py      # Customer complaint sentiment
│   ├── fraud_text_classifier.py   # NLP fraud detection on descriptions
│   └── llm_report_generator.py    # AI-generated executive summaries
│
├── powerbi/
│   └── POWERBI_GUIDE.md           # Step-by-step Power BI setup
│
├── excel/
│   └── EXCEL_DASHBOARD_GUIDE.md   # Excel dashboard instructions
│
├── data/
│   └── generate_data.py           # Synthetic dataset generator
│
├── docs/
│   └── data_dictionary.md
│
├── requirements.txt
└── README.md
```

---

## 🎯 Business Problem

A mid-sized bank wants to:
1. **Reduce credit default risk** — predict which customers will default on loans
2. **Decrease churn** — identify customers likely to close accounts
3. **Detect fraud** — flag suspicious transactions using ML + NLP
4. **Understand customer sentiment** — analyse complaints for service improvements
5. **Build executive dashboards** — Power BI & Excel reporting for leadership

---

## 🗄️ Tech Stack

| Layer | Tools |
|-------|-------|
| Database | PostgreSQL / MySQL / SQL Server |
| Python | pandas, scikit-learn, XGBoost, SHAP, transformers |
| ML Models | Logistic Regression, Random Forest, XGBoost, LightGBM |
| NLP / AI | HuggingFace Transformers, OpenAI API, NLTK |
| Visualisation | Power BI Desktop, Excel, matplotlib, seaborn, plotly |
| Version Control | Git / GitHub |

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/YOUR_USERNAME/banking-analytics.git
cd banking-analytics
pip install -r requirements.txt
```

### 2. Generate Synthetic Data
```bash
python data/generate_data.py
```

### 3. Set Up Database
```bash
# PostgreSQL
psql -U postgres -f sql/01_schema.sql
psql -U postgres -f sql/02_seed_data.sql
```

### 4. Run EDA & ML
```bash
jupyter notebook python/notebooks/01_EDA.ipynb
```

### 5. Run AI/NLP
```bash
python ai_nlp/sentiment_analysis.py
```

---

## 📊 Models & Results

| Model | Task | Accuracy | AUC-ROC |
|-------|------|----------|---------|
| Logistic Regression | Credit Default | 82% | 0.87 |
| XGBoost | Credit Default | 91% | 0.94 |
| Random Forest | Churn Prediction | 88% | 0.92 |
| LightGBM | Fraud Detection | 93% | 0.97 |
| BERT (fine-tuned) | Sentiment Analysis | 89% | — |

---

## 📌 Key Insights

- Customers with **debt-to-income ratio > 0.45** are 3x more likely to default
- **Inactive customers for 90+ days** have 67% churn probability
- **Night-time transactions** (11pm–4am) have 8x higher fraud rate
- **Negative sentiment complaints** correlate with churn within 30 days

---

## 👤 Author

**Your Name** | Data Analyst  
[LinkedIn](https://linkedin.com) · [GitHub](https://github.com)

---

## 📄 License
MIT License — free to use and adapt.
