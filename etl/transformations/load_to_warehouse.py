# etl/transformations/load_to_warehouse.py

import pandas as pd
import psycopg2
from sqlalchemy import create_engine
import numpy as np

# ── DB Connection ─────────────────────────────────────
DB_URL = "postgresql://postgres:postgres123@localhost:5432/fraud_analytics_db"
engine = create_engine(DB_URL)

def clean_dataframe(df):
    """Replace NaN with None for SQL compatibility."""
    return df.where(pd.notnull(df), None)

# ── Load Each Table ───────────────────────────────────
def load_users():
    df = pd.read_csv('data/raw/users.csv')
    df = df[['user_id','name','email','phone',
             'city','device_type','account_created_at','is_fraud_user']]
    df = clean_dataframe(df)
    df.to_sql('dim_users', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ dim_users:              {len(df):,} rows loaded")

def load_restaurants():
    df = pd.read_csv('data/raw/restaurants.csv')
    df = clean_dataframe(df)
    df.to_sql('dim_restaurants', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ dim_restaurants:        {len(df):,} rows loaded")

def load_partners():
    df = pd.read_csv('data/raw/delivery_partners.csv')
    df = df[['partner_id','name','city',
             'vehicle_type','joined_date','is_fraud_partner']]
    df = clean_dataframe(df)
    df.to_sql('dim_delivery_partners', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ dim_delivery_partners:  {len(df):,} rows loaded")

def load_orders():
    df = pd.read_csv('data/processed/orders_master.csv')
    df = df[['order_id','user_id','restaurant_id','partner_id',
             'order_value','delivery_time_mins','was_refunded',
             'used_promo','promo_code','order_timestamp',
             'hour_of_day','is_fraud_order']]
    df = clean_dataframe(df)
    df.to_sql('fact_orders', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ fact_orders:            {len(df):,} rows loaded")

def load_promotions():
    df = pd.read_csv('data/raw/promotions.csv')
    df = clean_dataframe(df)
    df.to_sql('dim_promotions', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ dim_promotions:         {len(df):,} rows loaded")

def load_risk_scores():
    df = pd.read_csv('data/processed/user_risk_scores.csv')
    df = df[['user_id','rule_score','ml_score','risk_score',
             'risk_band','refund_rate','promo_abuse_flag',
             'suspicious_delivery_flag']]
    df = clean_dataframe(df)
    df.to_sql('risk_scores', engine, if_exists='append',
              index=False, method='multi')
    print(f"✅ risk_scores:            {len(df):,} rows loaded")

# ── Verify Load ───────────────────────────────────────
def verify_load():
    queries = {
        'dim_users':             'SELECT COUNT(*) FROM dim_users',
        'dim_restaurants':       'SELECT COUNT(*) FROM dim_restaurants',
        'dim_delivery_partners': 'SELECT COUNT(*) FROM dim_delivery_partners',
        'fact_orders':           'SELECT COUNT(*) FROM fact_orders',
        'dim_promotions':        'SELECT COUNT(*) FROM dim_promotions',
        'risk_scores':           'SELECT COUNT(*) FROM risk_scores',
    }
    print("\n📋 Warehouse Row Counts:")
    with engine.connect() as conn:
        for table, query in queries.items():
            from sqlalchemy import text
            count = conn.execute(text(query)).scalar()
            print(f"   {table:<25} → {count:,} rows")

# ── Run Fraud Summary Query ───────────────────────────
def run_fraud_summary():
    query = """
        SELECT
            r.risk_band,
            COUNT(*)                            AS total_users,
            ROUND(AVG(r.risk_score)::numeric,2) AS avg_risk_score,
            ROUND(AVG(r.refund_rate)::numeric,3) AS avg_refund_rate,
            SUM(u.is_fraud_user)                AS actual_fraud_users
        FROM risk_scores r
        JOIN dim_users u ON r.user_id = u.user_id
        GROUP BY r.risk_band
        ORDER BY avg_risk_score DESC
    """
    from sqlalchemy import text
    with engine.connect() as conn:
        result = pd.read_sql(text(query), conn)
    print("\n📊 Fraud Risk Summary from Warehouse:")
    print(result.to_string(index=False))

# ── MAIN ──────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting ETL pipeline...\n")
    load_users()
    load_restaurants()
    load_partners()
    load_orders()
    load_promotions()
    load_risk_scores()
    verify_load()
    run_fraud_summary()
    print("\n✅ ETL pipeline complete!")