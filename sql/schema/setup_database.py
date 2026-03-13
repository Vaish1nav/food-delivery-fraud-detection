# sql/schema/setup_database.py

import psycopg2
import yaml

def create_database():
    # Connect to default postgres DB first
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="postgres",
        user="postgres",
        password="postgres123"  # change if different
    )
    conn.autocommit = True
    cur = conn.cursor()

    # Create our analytics database
    cur.execute("SELECT 1 FROM pg_database WHERE datname='fraud_analytics_db'")
    if not cur.fetchone():
        cur.execute("CREATE DATABASE fraud_analytics_db")
        print("✅ Database 'fraud_analytics_db' created")
    else:
        print("ℹ️  Database already exists")

    cur.close()
    conn.close()

    # Now connect to our new DB and run schema
    conn2 = psycopg2.connect(
        host="localhost",
        port=5432,
        database="fraud_analytics_db",
        user="postgres",
        password="postgres123"
    )
    cur2 = conn2.cursor()

    with open('sql/schema/create_tables.sql', 'r') as f:
        sql = f.read()

    cur2.execute(sql)
    conn2.commit()
    print("✅ All tables created successfully")

    # Verify tables
    cur2.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    tables = cur2.fetchall()
    print("\n📋 Tables in fraud_analytics_db:")
    for t in tables:
        print(f"   → {t[0]}")

    cur2.close()
    conn2.close()

if __name__ == "__main__":
    create_database()