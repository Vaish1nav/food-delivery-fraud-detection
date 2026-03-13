# src/alerts/fraud_alert_engine.py

import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, text

DB_URL = "postgresql://postgres:postgres123@localhost:5432/fraud_analytics_db"
engine = create_engine(DB_URL)

# ── Alert Rules ───────────────────────────────────────
ALERT_RULES = {
    'critical_user_detected': {
        'description': 'User flagged as CRITICAL risk',
        'severity':    'HIGH',
        'threshold':   'risk_band = CRITICAL'
    },
    'refund_rate_breach': {
        'description': 'User refund rate exceeds 60%',
        'severity':    'HIGH',
        'threshold':   'refund_rate >= 0.60'
    },
    'promo_abuse_detected': {
        'description': 'User part of promo abuse ring',
        'severity':    'MEDIUM',
        'threshold':   'promo_abuse_flag = 1'
    },
    'gps_spoof_detected': {
        'description': 'Suspicious delivery time detected',
        'severity':    'MEDIUM',
        'threshold':   'suspicious_delivery_flag = 1'
    }
}

# ── Check Each Rule ───────────────────────────────────
def check_alerts():
    alerts = []
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    with engine.connect() as conn:

        # Alert 1: Critical risk users
        result = conn.execute(text("""
            SELECT r.user_id, u.name, u.city,
                   r.risk_score, r.refund_rate
            FROM risk_scores r
            JOIN dim_users u ON r.user_id = u.user_id
            WHERE r.risk_band = 'CRITICAL'
            ORDER BY r.risk_score DESC
            LIMIT 5
        """))
        critical_users = result.fetchall()
        if critical_users:
            alerts.append({
                'alert_type':  'critical_user_detected',
                'severity':    'HIGH',
                'count':       len(critical_users),
                'message':     f'{len(critical_users)} CRITICAL risk users detected',
                'top_user':    critical_users[0][1],
                'top_city':    critical_users[0][2],
                'risk_score':  critical_users[0][3],
                'triggered_at': now
            })

        # Alert 2: High refund rate breach
        result = conn.execute(text("""
            SELECT COUNT(*) FROM risk_scores
            WHERE refund_rate >= 0.60
        """))
        refund_count = result.scalar()
        if refund_count > 0:
            alerts.append({
                'alert_type':  'refund_rate_breach',
                'severity':    'HIGH',
                'count':       refund_count,
                'message':     f'{refund_count} users with refund rate above 60%',
                'triggered_at': now
            })

        # Alert 3: Promo abuse ring
        result = conn.execute(text("""
            SELECT COUNT(*) FROM risk_scores
            WHERE promo_abuse_flag = 1
        """))
        promo_count = result.scalar()
        if promo_count > 0:
            alerts.append({
                'alert_type':  'promo_abuse_detected',
                'severity':    'MEDIUM',
                'count':       promo_count,
                'message':     f'{promo_count} users in promo abuse rings',
                'triggered_at': now
            })

        # Alert 4: GPS spoofing
        result = conn.execute(text("""
            SELECT COUNT(*) FROM risk_scores
            WHERE suspicious_delivery_flag = 1
        """))
        gps_count = result.scalar()
        if gps_count > 0:
            alerts.append({
                'alert_type':  'gps_spoof_detected',
                'severity':    'MEDIUM',
                'count':       gps_count,
                'message':     f'{gps_count} users with suspicious delivery times',
                'triggered_at': now
            })

    return alerts


# ── Format & Print Alerts ─────────────────────────────
def print_alerts(alerts):
    print("\n" + "="*60)
    print("🚨 FRAUD ALERT SYSTEM — RISK MONITORING REPORT")
    print(f"   Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    if not alerts:
        print("✅ No alerts triggered — all metrics within threshold")
        return

    high_alerts   = [a for a in alerts if a['severity'] == 'HIGH']
    medium_alerts = [a for a in alerts if a['severity'] == 'MEDIUM']

    print(f"\n🔴 HIGH Severity Alerts: {len(high_alerts)}")
    for alert in high_alerts:
        print(f"\n   ⚠️  {alert['alert_type'].upper()}")
        print(f"   📋 {alert['message']}")
        if 'top_user' in alert:
            print(f"   👤 Top risk user: {alert['top_user']} "
                  f"({alert['top_city']}) — Score: {alert['risk_score']}")
        print(f"   🕐 {alert['triggered_at']}")

    print(f"\n🟡 MEDIUM Severity Alerts: {len(medium_alerts)}")
    for alert in medium_alerts:
        print(f"\n   ⚠️  {alert['alert_type'].upper()}")
        print(f"   📋 {alert['message']}")
        print(f"   🕐 {alert['triggered_at']}")


# ── Save Alert Log ────────────────────────────────────
def save_alert_log(alerts):
    if not alerts:
        return
    df = pd.DataFrame(alerts)
    log_path = 'data/processed/alert_log.csv'

    try:
        existing = pd.read_csv(log_path)
        df = pd.concat([existing, df], ignore_index=True)
    except FileNotFoundError:
        pass

    df.to_csv(log_path, index=False)
    print(f"\n✅ Alert log saved → {log_path}")
    print(f"   Total alerts logged: {len(df)}")


# ── Summary Statistics ────────────────────────────────
def print_risk_summary():
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT
                risk_band,
                COUNT(*)                            AS users,
                ROUND(AVG(risk_score)::numeric, 1)  AS avg_score,
                ROUND(AVG(refund_rate)::numeric, 3) AS avg_refund,
                SUM(promo_abuse_flag)               AS promo_abusers,
                SUM(suspicious_delivery_flag)       AS gps_fraudsters
            FROM risk_scores
            GROUP BY risk_band
            ORDER BY avg_score DESC
        """))
        rows = result.fetchall()

    print("\n📊 CURRENT RISK SCORE DISTRIBUTION:")
    print(f"{'Band':<12}{'Users':<8}{'Avg Score':<12}"
          f"{'Refund Rate':<14}{'Promo Abuse':<14}{'GPS Fraud'}")
    print("-" * 65)
    for row in rows:
        print(f"{row[0]:<12}{row[1]:<8}{row[2]:<12}"
              f"{row[3]:<14}{row[4]:<14}{row[5]}")


# ── MAIN ──────────────────────────────────────────────
if __name__ == "__main__":
    alerts = check_alerts()
    print_alerts(alerts)
    print_risk_summary()
    save_alert_log(alerts)
    print("\n✅ Alert engine run complete!")