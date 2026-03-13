# src/scoring/risk_scorer.py

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import MinMaxScaler
import warnings
warnings.filterwarnings('ignore')


# ── STEP 1: Rule-Based Scoring ────────────────────────
def apply_rule_based_score(df):
    """
    Each rule adds points to the risk score.
    Transparent, explainable — used for compliance reporting.
    """
    score = pd.Series(0.0, index=df.index)

    # Rule 1: High refund rate
    score += (df['refund_rate'] >= 0.4)  * 25
    score += (df['refund_rate'] >= 0.6)  * 15  # extra penalty

    # Rule 2: Heavy promo abuse
    score += (df['promo_usage_rate'] >= 0.7) * 20
    score += (df['promo_abuse_flag'] == 1)   * 15

    # Rule 3: New account with high spend
    score += (
        (df['is_new_account'] == 1) &
        (df['avg_order_value'] >= 800)
    ) * 20

    # Rule 4: Suspicious delivery
    score += (df['suspicious_delivery_flag'] == 1) * 20

    # Rule 5: High velocity
    score += (df['high_velocity_flag'] == 1) * 10

    # Cap at 100
    return score.clip(0, 100)


# ── STEP 2: ML-Based Scoring ──────────────────────────
def train_ml_model(df):
    """
    Random Forest trained on your feature matrix.
    Returns fraud probability (0 to 1) per user.
    """
    feature_cols = [
        'refund_rate', 'promo_usage_rate', 'avg_order_value',
        'max_order_value', 'total_orders', 'total_refunds',
        'account_age_days', 'is_new_account', 'high_velocity_flag',
        'promo_abuse_flag', 'suspicious_delivery_flag',
        'avg_delivery_time', 'unique_promo_codes', 'total_promos_used'
    ]

    X = df[feature_cols].fillna(0)
    y = df['is_fraud_user']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=6,
        random_state=42,
        class_weight='balanced'  # handles fraud/normal imbalance
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\n📊 ML Model Performance:")
    print(classification_report(y_test, y_pred,
          target_names=['Normal', 'Fraud']))
    print(f"   ROC-AUC Score: {roc_auc_score(y_test, y_prob):.3f}")

    # Feature importance
    importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\n🔑 Top 5 Most Important Features:")
    print(importance.head(5).to_string(index=False))

    # Return probabilities for ALL data
    full_prob = model.predict_proba(X)[:, 1]
    return full_prob, model


# ── STEP 3: Combined Risk Score ───────────────────────
def combine_scores(rule_score, ml_prob):
    """
    Weighted combination:
    60% ML score + 40% rule score
    ML catches subtle patterns, rules catch obvious ones.
    """
    ml_score = ml_prob * 100          # convert to 0-100
    combined = (0.6 * ml_score) + (0.4 * rule_score)
    return combined.clip(0, 100).round(2)


# ── STEP 4: Assign Risk Bands ─────────────────────────
def assign_risk_band(score):
    if score >= 81:   return 'CRITICAL'
    elif score >= 61: return 'HIGH'
    elif score >= 31: return 'MEDIUM'
    else:             return 'LOW'


# ── MAIN ──────────────────────────────────────────────
def run_scoring():
    print("Loading feature matrix...")
    df = pd.read_csv('data/processed/user_features.csv')

    print("Applying rule-based scoring...")
    df['rule_score'] = apply_rule_based_score(df)

    print("Training ML model...")
    ml_prob, model = train_ml_model(df)
    df['ml_score'] = (ml_prob * 100).round(2)

    print("\nCombining scores...")
    df['risk_score'] = combine_scores(df['rule_score'], ml_prob)
    df['risk_band']  = df['risk_score'].apply(assign_risk_band)

    # Final output table
    output_cols = [
        'user_id', 'rule_score', 'ml_score', 'risk_score',
        'risk_band', 'is_fraud_user', 'refund_rate',
        'promo_abuse_flag', 'suspicious_delivery_flag'
    ]
    results = df[output_cols].sort_values('risk_score', ascending=False)
    results.to_csv('data/processed/user_risk_scores.csv', index=False)

    print("\n📊 Risk Band Distribution:")
    print(results['risk_band'].value_counts())

    print("\n📊 Risk Band vs Actual Fraud:")
    pivot = pd.crosstab(results['risk_band'],
                        results['is_fraud_user'],
                        margins=True)
    pivot.columns = ['Normal', 'Fraud', 'Total']
    print(pivot)

    print(f"\n✅ Risk scores saved to data/processed/user_risk_scores.csv")
    print(f"\n🏆 Top 10 Highest Risk Users:")
    print(results.head(10).to_string(index=False))

    return results


if __name__ == "__main__":
    run_scoring()