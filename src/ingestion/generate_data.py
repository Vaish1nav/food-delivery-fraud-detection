# src/ingestion/generate_data.py

import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker('en_IN')  # Indian locale - gives Indian names, addresses
random.seed(42)
np.random.seed(42)

# ── CONFIG ──────────────────────────────────────────
N_USERS = 1000
N_FRAUD_USERS = 80   # ~8% fraud rate, realistic for food delivery

CITIES = ['Bengaluru', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Pune']
DEVICES = ['Android', 'iOS', 'Web']

# ── HELPER: random date within last 6 months ────────
def random_date(days_back=180):
    return datetime.now() - timedelta(days=random.randint(0, days_back))

# ── GENERATE USERS ───────────────────────────────────
def generate_users(n=N_USERS):
    users = []
    for i in range(n):
        is_fraud = i < N_FRAUD_USERS  # first 80 are fraud users

        # Fraud users have newer accounts (fake new-user accounts)
        account_age_days = random.randint(0, 7) if is_fraud \
                           else random.randint(30, 540)

        users.append({
            'user_id': f'USR{1000 + i}',
            'name': fake.name(),
            'email': fake.email(),
            'phone': fake.phone_number(),
            'city': random.choice(CITIES),
            'device_type': random.choice(DEVICES),
            'account_created_at': datetime.now() - timedelta(days=account_age_days),
            'is_fraud_user': int(is_fraud)   # ground truth label
        })

    df = pd.DataFrame(users)
    # Shuffle so fraud users aren't all at the top
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    return df

# ── RUN ──────────────────────────────────────────────


# ── GENERATE RESTAURANTS ─────────────────────────────
def generate_restaurants(n=200):
    cuisines = ['North Indian', 'South Indian', 'Chinese', 'Pizza', 
                'Biryani', 'Burgers', 'Desserts', 'Street Food']
    restaurants = []
    for i in range(n):
        restaurants.append({
            'restaurant_id': f'REST{2000 + i}',
            'name': fake.company() + ' Kitchen',
            'city': random.choice(CITIES),
            'cuisine_type': random.choice(cuisines),
            'avg_rating': round(random.uniform(3.0, 5.0), 1),
            'is_active': random.choice([1, 1, 1, 0])  # 75% active
        })
    return pd.DataFrame(restaurants)


# ── GENERATE DELIVERY PARTNERS ───────────────────────
def generate_delivery_partners(n=300):
    partners = []
    for i in range(n):
        is_fraud = i < 20  # 20 fraudulent partners (~7%)
        partners.append({
            'partner_id': f'DEL{3000 + i}',
            'name': fake.name(),
            'city': random.choice(CITIES),
            'vehicle_type': random.choice(['Bike', 'Scooter', 'Bicycle']),
            'joined_date': random_date(365),
            'is_fraud_partner': int(is_fraud)
        })
    df = pd.DataFrame(partners)
    return df.sample(frac=1, random_state=42).reset_index(drop=True)


# ── GENERATE ORDERS ───────────────────────────────────
def generate_orders(users_df, restaurants_df, partners_df, n=5000):
    orders = []
    fraud_users = users_df[users_df['is_fraud_user'] == 1]['user_id'].tolist()
    fraud_partners = partners_df[partners_df['is_fraud_partner'] == 1]['partner_id'].tolist()
    normal_users = users_df[users_df['is_fraud_user'] == 0]['user_id'].tolist()

    for i in range(n):
        # Fraud orders = 15% of all orders
        is_fraud_order = random.random() < 0.15

        if is_fraud_order:
            user_id = random.choice(fraud_users)
            partner_id = random.choice(fraud_partners)
            order_value = round(random.uniform(600, 1500), 2)  # unusually high
            delivery_time = random.randint(2, 8)               # suspiciously fast
            was_refunded = random.random() < 0.65              # high refund rate
            used_promo = random.random() < 0.80                # heavy promo use
        else:
            user_id = random.choice(normal_users)
            partner_id = random.choice(partners_df['partner_id'].tolist())
            order_value = round(random.uniform(150, 800), 2)
            delivery_time = random.randint(20, 60)
            was_refunded = random.random() < 0.05
            used_promo = random.random() < 0.25

        order_time = random_date(180)

        orders.append({
            'order_id': f'ORD{4000 + i}',
            'user_id': user_id,
            'restaurant_id': random.choice(restaurants_df['restaurant_id'].tolist()),
            'partner_id': partner_id,
            'order_value': order_value,
            'delivery_time_mins': delivery_time,
            'was_refunded': int(was_refunded),
            'used_promo': int(used_promo),
            'promo_code': f'PROMO{random.randint(1,10)}' if used_promo else None,
            'order_timestamp': order_time,
            'hour_of_day': order_time.hour,
            'is_fraud_order': int(is_fraud_order)
        })

    return pd.DataFrame(orders)


# ── GENERATE PROMOTIONS TABLE ─────────────────────────
def generate_promotions(orders_df):
    promo_orders = orders_df[orders_df['used_promo'] == 1].copy()
    promos = []
    for _, row in promo_orders.iterrows():
        promos.append({
            'promo_id': f'P{random.randint(10000,99999)}',
            'order_id': row['order_id'],
            'user_id': row['user_id'],
            'promo_code': row['promo_code'],
            'discount_amount': round(random.uniform(30, 200), 2),
            'applied_at': row['order_timestamp']
        })
    return pd.DataFrame(promos)


# ── MAIN: GENERATE ALL & SAVE ─────────────────────────
if __name__ == "__main__":
    print("Generating all tables...")

    users_df = generate_users()
    restaurants_df = generate_restaurants()
    partners_df = generate_delivery_partners()
    orders_df = generate_orders(users_df, restaurants_df, partners_df)
    promos_df = generate_promotions(orders_df)

    # Save all to CSV
    users_df.to_csv('data/raw/users.csv', index=False)
    restaurants_df.to_csv('data/raw/restaurants.csv', index=False)
    partners_df.to_csv('data/raw/delivery_partners.csv', index=False)
    orders_df.to_csv('data/raw/orders.csv', index=False)
    promos_df.to_csv('data/raw/promotions.csv', index=False)

    print(f"✅ Users:              {len(users_df):,}")
    print(f"✅ Restaurants:        {len(restaurants_df):,}")
    print(f"✅ Delivery Partners:  {len(partners_df):,}")
    print(f"✅ Orders:             {len(orders_df):,}")
    print(f"✅ Promotions used:    {len(promos_df):,}")
    print(f"\n📊 Fraud Summary:")
    print(f"   Fraud orders:   {orders_df['is_fraud_order'].sum():,} ({orders_df['is_fraud_order'].mean()*100:.1f}%)")
    print(f"   Refund rate:    {orders_df['was_refunded'].mean()*100:.1f}%")
    print(f"\n✅ All files saved to data/raw/")