# src/feature_engineering/build_features.py

import pandas as pd
import numpy as np
from datetime import datetime

def load_data():
    orders   = pd.read_csv('data/processed/orders_master.csv')
    promos   = pd.read_csv('data/raw/promotions.csv')
    partners = pd.read_csv('data/raw/delivery_partners.csv')
    orders['order_timestamp'] = pd.to_datetime(orders['order_timestamp'])
    orders['account_created_at'] = pd.to_datetime(orders['account_created_at'])
    return orders, promos, partners


# ── GROUP 1: User Behaviour Features ─────────────────
def build_user_features(orders):
    """
    Aggregates every user's order history into fraud signals.
    One row per user.
    """
    features = orders.groupby('user_id').agg(
        total_orders        = ('order_id',            'count'),
        total_spend         = ('order_value',          'sum'),
        avg_order_value     = ('order_value',          'mean'),
        max_order_value     = ('order_value',          'max'),
        total_refunds       = ('was_refunded',         'sum'),
        total_promos_used   = ('used_promo',           'sum'),
        unique_restaurants  = ('restaurant_id',        'nunique'),
        unique_promo_codes  = ('promo_code',           'nunique'),
        is_fraud_user       = ('is_fraud_user',        'max'),
    ).reset_index()

    # Derived ratios - these are the real fraud signals
    features['refund_rate'] = (
        features['total_refunds'] / features['total_orders']
    ).round(4)

    features['promo_usage_rate'] = (
        features['total_promos_used'] / features['total_orders']
    ).round(4)

    features['avg_restaurants_per_order'] = (
        features['unique_restaurants'] / features['total_orders']
    ).round(4)

    return features


# ── GROUP 2: Account Age Feature ─────────────────────
def build_account_age_features(orders, features):
    """
    New accounts placing high-value orders = fake new-user fraud.
    """
    account_info = orders.groupby('user_id').agg(
        account_created_at = ('account_created_at', 'min'),
        first_order_date   = ('order_timestamp',    'min')
    ).reset_index()

    now = datetime.now()
    account_info['account_age_days'] = (
        now - account_info['account_created_at']
    ).dt.days

    account_info['is_new_account'] = (
        account_info['account_age_days'] <= 7
    ).astype(int)

    return features.merge(
        account_info[['user_id', 'account_age_days', 'is_new_account']],
        on='user_id', how='left'
    )


# ── GROUP 3: Velocity Features ────────────────────────
def build_velocity_features(orders, features):
    """
    How many orders per day? Bots and fraud rings 
    place orders in bursts.
    """
    orders['order_date'] = orders['order_timestamp'].dt.date

    daily_velocity = orders.groupby(
        ['user_id', 'order_date']
    )['order_id'].count().reset_index()
    daily_velocity.columns = ['user_id', 'order_date', 'orders_that_day']

    velocity_agg = daily_velocity.groupby('user_id').agg(
        max_orders_single_day = ('orders_that_day', 'max'),
        avg_orders_per_day    = ('orders_that_day', 'mean')
    ).reset_index()

    velocity_agg['high_velocity_flag'] = (
        velocity_agg['max_orders_single_day'] >= 5
    ).astype(int)

    return features.merge(velocity_agg, on='user_id', how='left')


# ── GROUP 4: Promo Abuse Features ─────────────────────
def build_promo_features(orders, promos, features):
    """
    Same promo used across multiple accounts = abuse ring.
    """
    if promos.empty:
        features['promo_abuse_flag'] = 0
        return features

    promo_overlap = promos.groupby('promo_code').agg(
        accounts_sharing_promo = ('user_id', 'nunique')
    ).reset_index()

    # Tag users who used an abused promo code
    abused_promos = promo_overlap[
        promo_overlap['accounts_sharing_promo'] >= 3
    ]['promo_code'].tolist()

    user_promo_abuse = promos[
        promos['promo_code'].isin(abused_promos)
    ]['user_id'].unique()

    features['promo_abuse_flag'] = (
        features['user_id'].isin(user_promo_abuse)
    ).astype(int)

    return features


# ── GROUP 5: Delivery Anomaly Features ───────────────
def build_delivery_features(orders, features):
    """
    Delivery in <5 mins = GPS spoofing by partner.
    Tag the user who received such orders.
    """
    delivery_agg = orders.groupby('user_id').agg(
        avg_delivery_time   = ('delivery_time_mins', 'mean'),
        min_delivery_time   = ('delivery_time_mins', 'min'),
    ).reset_index()

    delivery_agg['suspicious_delivery_flag'] = (
        delivery_agg['min_delivery_time'] < 5
    ).astype(int)

    return features.merge(delivery_agg, on='user_id', how='left')


# ── MASTER BUILDER ────────────────────────────────────
def build_all_features():
    print("Loading data...")
    orders, promos, partners = load_data()

    print("Building feature groups...")
    features = build_user_features(orders)
    features = build_account_age_features(orders, features)
    features = build_velocity_features(orders, features)
    features = build_promo_features(orders, promos, features)
    features = build_delivery_features(orders, features)

    # Fill any nulls with 0
    features = features.fillna(0)

    # Save
    features.to_csv('data/processed/user_features.csv', index=False)

    print(f"\n✅ Feature matrix built: {features.shape}")
    print(f"   Features per user: {features.shape[1]}")
    print(f"\nFeature columns:")
    for col in features.columns:
        print(f"   → {col}")

    print(f"\n📊 Fraud vs Normal comparison:")
    cols = ['refund_rate','promo_usage_rate',
            'avg_order_value','high_velocity_flag',
            'suspicious_delivery_flag','promo_abuse_flag']
    print(features.groupby('is_fraud_user')[cols].mean().round(3))

    return features


if __name__ == "__main__":
    build_all_features()