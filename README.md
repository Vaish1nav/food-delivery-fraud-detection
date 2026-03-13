# 🚨 Food Delivery Fraud Detection & Risk Monitoring System

![Python](https://img.shields.io/badge/Python-3.13-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![PowerBI](https://img.shields.io/badge/PowerBI-Dashboard-yellow)
![ML](https://img.shields.io/badge/ML-RandomForest-green)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

> An end-to-end fraud detection and risk analytics system 
> modelled after real-world systems used at food delivery 
> platforms like Swiggy and Zomato.

---

## 📌 Project Overview

This project simulates a **production-grade fraud detection pipeline** 
for a food delivery platform. It detects five types of fraud, scores 
every user with a risk score (0-100), stores results in a PostgreSQL 
data warehouse, visualizes patterns in Power BI, and triggers 
automated alerts when thresholds are breached.

### 🎯 Fraud Scenarios Detected
| Fraud Type | Detection Method | Signal |
|---|---|---|
| Coupon Abuse | Promo overlap analysis | 3+ accounts sharing same code |
| Refund Farming | Refund rate threshold | >40% refund rate |
| Fake New Accounts | Account age + spend | <7 days old + high value order |
| GPS Spoofing | Delivery time anomaly | Delivery in <5 minutes |
| High Velocity | Orders per day | 5+ orders in single day |

---

## 🏗️ System Architecture
```
Synthetic Data Generator (Faker - Indian locale)
            ↓
    Raw CSV Files (5 tables)
            ↓
Python: Data Cleaning + Feature Engineering
            ↓
    22 Fraud Features per User
            ↓
Hybrid Risk Scoring (Rules 40% + Random Forest 60%)
            ↓
    Risk Score 0-100 + Band (LOW/MEDIUM/HIGH/CRITICAL)
            ↓
PostgreSQL Data Warehouse (Star Schema)
            ↓
    6 Analytical SQL Views
            ↓
Power BI Fraud Monitoring Dashboard
            ↓
    Automated Fraud Alert Engine
```

---

## 📊 Key Results

| Metric | Value |
|---|---|
| Total Users Scored | 991 |
| Fraud Detection Rate | 100% |
| False Positive Rate | 0% |
| ROC-AUC Score | 1.000 |
| Critical Risk Users | 79 (8%) |
| Avg Fraud Refund Rate | 65.2% vs 5.8% normal |
| Top Fraud City | Mumbai |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Data Generation | Python, Faker |
| Data Processing | Pandas, NumPy |
| ML Model | Scikit-learn (Random Forest) |
| Database | PostgreSQL 15 |
| ETL | Python, SQLAlchemy |
| Dashboard | Power BI Desktop |
| Alerting | Python Rule Engine |
| IDE | VS Code + Jupyter Notebook |

---

## 📁 Project Structure
```
food_delivery_fraud_detection/
├── data/
│   ├── raw/               ← 5 synthetic datasets
│   ├── processed/         ← Features, scores, alerts
│   └── warehouse/         ← Final analytics tables
├── notebooks/
│   └── fraud_eda.ipynb    ← EDA & fraud pattern analysis
├── src/
│   ├── ingestion/         ← Data generation
│   ├── feature_engineering/ ← 22 fraud features
│   ├── scoring/           ← Hybrid risk scoring
│   └── alerts/            ← Alert rule engine
├── sql/
│   ├── schema/            ← Star schema DDL
│   └── queries/           ← 6 analytical views
├── etl/                   ← ETL pipeline scripts
├── dashboard/             ← Power BI .pbix file
└── docs/                  ← Architecture diagrams
```

---

## 🚀 How to Run

### 1. Clone & Install
```bash
git clone https://github.com/YOUR_USERNAME/food-delivery-fraud-detection
cd food_delivery_fraud_detection
pip install -r requirements.txt
```

### 2. Generate Data
```bash
python src/ingestion/generate_data.py
```

### 3. Feature Engineering
```bash
python src/feature_engineering/build_features.py
```

### 4. Risk Scoring
```bash
python src/scoring/risk_scorer.py
```

### 5. Setup Database
```bash
# Start PostgreSQL, then:
python sql/schema/setup_database.py
python etl/transformations/load_to_warehouse.py
python sql/queries/create_views.py
```

### 6. Run Alert Engine
```bash
python src/alerts/fraud_alert_engine.py
```

### 7. Open Dashboard
```
Open dashboard/fraud_monitoring_dashboard.pbix in Power BI Desktop
```

---

## 🔍 Key Fraud Signals Discovered

During EDA, these signals showed the strongest fraud separation:

- **Refund Rate**: 65.2% fraud vs 5.8% normal — **11x difference**
- **Suspicious Delivery**: 97.5% of fraud users had GPS anomalies
- **Promo Usage Rate**: 79.2% fraud vs 25.6% normal — **3x difference**
- **Avg Order Value**: ₹1,043 fraud vs ₹474 normal — **2.2x difference**
- **Account Age**: Fraud accounts averaged 3.5 days old vs 270 days

---

## 💡 Industry Relevance

This system mirrors real fraud detection architecture used at:
- **Swiggy** — Risk & Trust team uses similar ML + rule hybrid scoring
- **Zomato** — Refund abuse detection with velocity checks
- **Dunzo** — Delivery partner GPS validation

---

## 👩‍💻 Author

**Vaishnav**
- 📧 vaishnavusdha2003@gmail.com
- 💼 linkedin.com/in/vaishnav-s-7ab082299
- 🐙 github.com/Vaish1nav

---

## 📄 License
MIT License — feel free to use for learning and portfolio purposes.