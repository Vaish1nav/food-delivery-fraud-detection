# sql/queries/create_views.py

from sqlalchemy import create_engine, text

engine = create_engine(
    'postgresql://postgres:postgres123@localhost:5432/fraud_analytics_db'
)

with open('sql/queries/fraud_analytics.sql') as f:
    sql = f.read()

with engine.connect() as conn:
    conn.execute(text(sql))
    conn.commit()

    result = conn.execute(text(
        "SELECT table_name FROM information_schema.views "
        "WHERE table_schema='public'"
    ))

    print('Views created:')
    for r in result:
        print(f'  → {r[0]}')

print('✅ All views ready for Power BI!')