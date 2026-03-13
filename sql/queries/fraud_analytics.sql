-- sql/queries/fraud_analytics.sql
-- Fraud Analytics Queries for Power BI Dashboard

-- ── Query 1: Daily Fraud Trend ────────────────────────
-- Shows fraud orders over time — used for trend line chart
CREATE OR REPLACE VIEW vw_daily_fraud_trend AS
SELECT
    DATE(order_timestamp)           AS order_date,
    COUNT(*)                        AS total_orders,
    SUM(is_fraud_order)             AS fraud_orders,
    ROUND(SUM(is_fraud_order) * 100.0 / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(SUM(order_value)::numeric, 2)              AS total_revenue,
    ROUND(SUM(CASE WHEN was_refunded=1 
              THEN order_value ELSE 0 END)::numeric,2) AS refund_amount
FROM fact_orders
GROUP BY DATE(order_timestamp)
ORDER BY order_date;

-- ── Query 2: City-wise Fraud Summary ─────────────────
-- For map/bar chart in dashboard
CREATE OR REPLACE VIEW vw_city_fraud_summary AS
SELECT
    u.city,
    COUNT(DISTINCT o.user_id)       AS total_users,
    COUNT(o.order_id)               AS total_orders,
    SUM(o.is_fraud_order)           AS fraud_orders,
    ROUND(SUM(o.is_fraud_order) * 100.0 / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(AVG(o.order_value)::numeric, 2)              AS avg_order_value,
    SUM(o.was_refunded)             AS total_refunds
FROM fact_orders o
JOIN dim_users u ON o.user_id = u.user_id
GROUP BY u.city
ORDER BY fraud_orders DESC;

-- ── Query 3: Risk Band Summary ────────────────────────
-- KPI cards in dashboard
CREATE OR REPLACE VIEW vw_risk_band_summary AS
SELECT
    r.risk_band,
    COUNT(*)                                AS total_users,
    ROUND(AVG(r.risk_score)::numeric, 2)   AS avg_risk_score,
    ROUND(AVG(r.refund_rate)::numeric, 3)  AS avg_refund_rate,
    SUM(r.promo_abuse_flag)                AS promo_abusers,
    SUM(r.suspicious_delivery_flag)        AS delivery_fraudsters,
    SUM(u.is_fraud_user)                   AS confirmed_fraud_users
FROM risk_scores r
JOIN dim_users u ON r.user_id = u.user_id
GROUP BY r.risk_band
ORDER BY avg_risk_score DESC;

-- ── Query 4: Hourly Fraud Pattern ─────────────────────
-- Heatmap of when fraud happens
CREATE OR REPLACE VIEW vw_hourly_fraud_pattern AS
SELECT
    hour_of_day,
    COUNT(*)                        AS total_orders,
    SUM(is_fraud_order)             AS fraud_orders,
    ROUND(SUM(is_fraud_order) * 100.0 / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(AVG(order_value)::numeric, 2)              AS avg_order_value
FROM fact_orders
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- ── Query 5: Top High Risk Users ──────────────────────
-- Table visual in dashboard
CREATE OR REPLACE VIEW vw_top_risk_users AS
SELECT
    r.user_id,
    u.name,
    u.city,
    u.device_type,
    r.risk_band,
    r.risk_score,
    r.refund_rate,
    r.promo_abuse_flag,
    r.suspicious_delivery_flag,
    r.ml_score,
    r.rule_score
FROM risk_scores r
JOIN dim_users u ON r.user_id = u.user_id
WHERE r.risk_band IN ('CRITICAL', 'HIGH')
ORDER BY r.risk_score DESC;

-- ── Query 6: Promo Abuse Summary ──────────────────────
CREATE OR REPLACE VIEW vw_promo_abuse_summary AS
SELECT
    promo_code,
    COUNT(DISTINCT user_id)         AS unique_users,
    COUNT(*)                        AS times_used,
    ROUND(SUM(discount_amount)::numeric, 2) AS total_discount_given,
    CASE WHEN COUNT(DISTINCT user_id) >= 3 
         THEN 'ABUSED' ELSE 'NORMAL' END    AS promo_status
FROM dim_promotions
GROUP BY promo_code
ORDER BY unique_users DESC;