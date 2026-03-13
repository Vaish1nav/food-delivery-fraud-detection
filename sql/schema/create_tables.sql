-- sql/schema/create_tables.sql
-- Food Delivery Fraud Detection - Analytics Warehouse

-- ── Drop if exists (for re-runs) ─────────────────────
DROP TABLE IF EXISTS fact_orders CASCADE;
DROP TABLE IF EXISTS dim_users CASCADE;
DROP TABLE IF EXISTS dim_restaurants CASCADE;
DROP TABLE IF EXISTS dim_delivery_partners CASCADE;
DROP TABLE IF EXISTS dim_promotions CASCADE;
DROP TABLE IF EXISTS risk_scores CASCADE;

-- ── Dimension: Users ─────────────────────────────────
CREATE TABLE dim_users (
    user_id          VARCHAR(20) PRIMARY KEY,
    name             VARCHAR(100),
    email            VARCHAR(100),
    phone            VARCHAR(20),
    city             VARCHAR(50),
    device_type      VARCHAR(20),
    account_created_at TIMESTAMP,
    is_fraud_user    SMALLINT DEFAULT 0,
    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Dimension: Restaurants ───────────────────────────
CREATE TABLE dim_restaurants (
    restaurant_id    VARCHAR(20) PRIMARY KEY,
    name             VARCHAR(100),
    city             VARCHAR(50),
    cuisine_type     VARCHAR(50),
    avg_rating       NUMERIC(3,1),
    is_active        SMALLINT DEFAULT 1
);

-- ── Dimension: Delivery Partners ─────────────────────
CREATE TABLE dim_delivery_partners (
    partner_id       VARCHAR(20) PRIMARY KEY,
    name             VARCHAR(100),
    city             VARCHAR(50),
    vehicle_type     VARCHAR(20),
    joined_date      TIMESTAMP,
    is_fraud_partner SMALLINT DEFAULT 0
);

-- ── Fact Table: Orders ───────────────────────────────
CREATE TABLE fact_orders (
    order_id             VARCHAR(20) PRIMARY KEY,
    user_id              VARCHAR(20) REFERENCES dim_users(user_id),
    restaurant_id        VARCHAR(20) REFERENCES dim_restaurants(restaurant_id),
    partner_id           VARCHAR(20) REFERENCES dim_delivery_partners(partner_id),
    order_value          NUMERIC(10,2),
    delivery_time_mins   INTEGER,
    was_refunded         SMALLINT DEFAULT 0,
    used_promo           SMALLINT DEFAULT 0,
    promo_code           VARCHAR(20),
    order_timestamp      TIMESTAMP,
    hour_of_day          SMALLINT,
    is_fraud_order       SMALLINT DEFAULT 0,
    created_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Dimension: Promotions ────────────────────────────
CREATE TABLE dim_promotions (
    promo_id         VARCHAR(20),
    order_id         VARCHAR(20) REFERENCES fact_orders(order_id),
    user_id          VARCHAR(20) REFERENCES dim_users(user_id),
    promo_code       VARCHAR(20),
    discount_amount  NUMERIC(10,2),
    applied_at       TIMESTAMP
);

-- ── Risk Scores (output of scoring engine) ───────────
CREATE TABLE risk_scores (
    user_id                  VARCHAR(20) PRIMARY KEY 
                             REFERENCES dim_users(user_id),
    rule_score               NUMERIC(5,2),
    ml_score                 NUMERIC(5,2),
    risk_score               NUMERIC(5,2),
    risk_band                VARCHAR(20),
    refund_rate              NUMERIC(5,4),
    promo_abuse_flag         SMALLINT,
    suspicious_delivery_flag SMALLINT,
    scored_at                TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Indexes for dashboard query performance ──────────
CREATE INDEX idx_orders_user    ON fact_orders(user_id);
CREATE INDEX idx_orders_time    ON fact_orders(order_timestamp);
CREATE INDEX idx_orders_fraud   ON fact_orders(is_fraud_order);
CREATE INDEX idx_risk_band      ON risk_scores(risk_band);

-- Verify
SELECT 'Tables created successfully' AS status;