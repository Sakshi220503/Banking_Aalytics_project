"""
sentiment_analysis.py
Customer Complaint Sentiment Analysis + AI Executive Summary Generator
Uses: HuggingFace Transformers (FinBERT / distilbert) + Anthropic Claude API
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

# ─────────────────────────────────────────────────────────────────
# OPTION A: Lightweight rule-based sentiment (no GPU needed)
# Swap the Transformer block for HuggingFace when GPU is available
# ─────────────────────────────────────────────────────────────────
from textblob import TextBlob
import nltk
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

DATA_DIR   = os.path.join(os.path.dirname(__file__), '../../data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../../outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────────────────
# 1. LOAD COMPLAINTS
# ─────────────────────────────────────────────────────────────────
def load_complaints():
    path = f'{DATA_DIR}/complaints.csv'
    if not os.path.exists(path):
        raise FileNotFoundError("Run data/generate_data.py first.")
    df = pd.read_csv(path)
    print(f"  Loaded {len(df):,} complaints")
    return df


# ─────────────────────────────────────────────────────────────────
# 2. TEXTBLOB SENTIMENT (Baseline — swap for Transformers optionally)
# ─────────────────────────────────────────────────────────────────
def analyse_sentiment_textblob(df):
    print("  Running TextBlob sentiment analysis...")

    scores  = []
    labels  = []
    for text in df['complaint_text']:
        blob      = TextBlob(str(text))
        polarity  = blob.sentiment.polarity   # -1 to +1
        scores.append(round(polarity, 4))
        if polarity < -0.1:
            labels.append('NEGATIVE')
        elif polarity > 0.1:
            labels.append('POSITIVE')
        else:
            labels.append('NEUTRAL')

    df['predicted_sentiment_score'] = scores
    df['predicted_sentiment_label'] = labels
    return df


# ─────────────────────────────────────────────────────────────────
# 2b. TRANSFORMER-BASED SENTIMENT (HuggingFace — GPU recommended)
# ─────────────────────────────────────────────────────────────────
def analyse_sentiment_transformer(df):
    """
    Uncomment and use this function if you have GPU / HuggingFace available.
    Model: ProsusAI/finbert (finance-specific BERT)
    """
    from transformers import pipeline

    print("  Loading FinBERT sentiment model...")
    nlp = pipeline(
        "text-classification",
        model="ProsusAI/finbert",
        tokenizer="ProsusAI/finbert",
        device=0  # set to -1 for CPU
    )

    # Truncate long texts
    texts = [t[:512] for t in df['complaint_text'].tolist()]
    results = nlp(texts, batch_size=32)

    label_map = {'positive': 'POSITIVE', 'negative': 'NEGATIVE', 'neutral': 'NEUTRAL'}
    df['predicted_sentiment_score'] = [r['score'] if r['label'] == 'positive'
                                        else -r['score'] if r['label'] == 'negative'
                                        else 0 for r in results]
    df['predicted_sentiment_label'] = [label_map[r['label']] for r in results]
    return df


# ─────────────────────────────────────────────────────────────────
# 3. KEYWORD EXTRACTION (Top issues)
# ─────────────────────────────────────────────────────────────────
def extract_keywords(df):
    from collections import Counter
    import re
    from nltk.corpus import stopwords

    stop_words = set(stopwords.words('english'))
    extra_stop = {'account', 'bank', 'please', 'would', 'could', 'issue', 'also', 'like'}
    stop_words.update(extra_stop)

    all_words = []
    for text in df[df['predicted_sentiment_label'] == 'NEGATIVE']['complaint_text']:
        words = re.findall(r'\b[a-z]{4,}\b', str(text).lower())
        all_words.extend([w for w in words if w not in stop_words])

    top_keywords = Counter(all_words).most_common(15)
    print("\n  Top 15 keywords in NEGATIVE complaints:")
    for word, count in top_keywords:
        print(f"    {word:<20} {count:>4}")

    return top_keywords


# ─────────────────────────────────────────────────────────────────
# 4. AI SUMMARY GENERATOR (Calls Claude API)
# ─────────────────────────────────────────────────────────────────
def generate_ai_summary(df):
    """
    Generates an executive summary using the Anthropic Claude API.
    Requires ANTHROPIC_API_KEY environment variable.
    """
    import anthropic

    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("  ⚠️  ANTHROPIC_API_KEY not set. Skipping AI summary.")
        return None

    client = anthropic.Anthropic(api_key=api_key)

    # Build stats for prompt
    sentiment_counts  = df['predicted_sentiment_label'].value_counts().to_dict()
    category_counts   = df['category'].value_counts().to_dict()
    resolution_rate   = df['resolved'].mean()
    avg_resolve_days  = df['resolution_days'].mean()

    # Sample negative complaints
    neg_samples = df[df['predicted_sentiment_label'] == 'NEGATIVE']['complaint_text'].head(5).tolist()

    prompt = f"""
You are a senior data analyst at a UK retail bank. Analyse the following customer complaint statistics 
and write a concise executive summary (3–4 paragraphs) with key findings and 3 actionable recommendations.

COMPLAINT STATISTICS (Last 12 Months):
- Total complaints: {len(df):,}
- Sentiment breakdown: {sentiment_counts}
- Categories: {category_counts}
- Resolution rate: {resolution_rate:.1%}
- Average resolution time: {avg_resolve_days:.1f} days

SAMPLE NEGATIVE COMPLAINTS:
{chr(10).join(f'- "{c}"' for c in neg_samples)}

Write the executive summary in a professional banking tone. 
Format with: Executive Summary, Key Findings, Recommendations.
"""

    print("\n  Calling Claude API for executive summary...")
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )

    summary = message.content[0].text
    with open(f'{OUTPUT_DIR}/ai_executive_summary.txt', 'w') as f:
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write(summary)

    print(f"  ✅ Executive summary saved to {OUTPUT_DIR}/ai_executive_summary.txt")
    return summary


# ─────────────────────────────────────────────────────────────────
# 5. FRAUD TEXT CLASSIFIER
# ─────────────────────────────────────────────────────────────────
def classify_fraud_descriptions(df_txns):
    """
    Simple keyword-based fraud detection on transaction descriptions.
    In production: replace with fine-tuned BERT classifier.
    """
    fraud_keywords = [
        'unauthorised', 'unauthorized', 'suspicious', 'fraud', 'scam',
        'unknown merchant', 'unrecognised', 'dispute', 'hacked',
        'foreign transaction', 'unusual activity'
    ]

    def fraud_score_text(description):
        desc_lower = str(description).lower()
        hits = sum(1 for kw in fraud_keywords if kw in desc_lower)
        return min(hits / len(fraud_keywords), 1.0)

    df_txns['text_fraud_score'] = df_txns['description'].apply(fraud_score_text)
    df_txns['text_fraud_flag']  = df_txns['text_fraud_score'] > 0.1
    return df_txns


# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 60)
    print("  BANKING AI / NLP PIPELINE")
    print("=" * 60)

    print("\n[1/4] Loading complaint data...")
    df = load_complaints()

    print("\n[2/4] Running sentiment analysis...")
    df = analyse_sentiment_textblob(df)

    # Accuracy vs ground truth (from generate_data.py labels)
    if 'sentiment_label' in df.columns:
        matches = (df['predicted_sentiment_label'] == df['sentiment_label']).mean()
        print(f"  Accuracy vs seed labels: {matches:.2%}")

    print("\n[3/4] Extracting complaint keywords...")
    extract_keywords(df)

    print("\n[4/4] Generating AI executive summary...")
    generate_ai_summary(df)

    # Save enriched dataset
    out_path = f'{OUTPUT_DIR}/complaints_with_sentiment.csv'
    df.to_csv(out_path, index=False)
    print(f"\n  ✅ Enriched complaints saved to {out_path}")

    # Summary stats
    print("\n📊 Sentiment Distribution:")
    print(df['predicted_sentiment_label'].value_counts(normalize=True).apply(lambda x: f"{x:.1%}"))
