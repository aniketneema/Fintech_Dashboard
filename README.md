# 🏦 FinSight — Fintech Analytics Suite

Enterprise-grade fintech intelligence dashboard built with Streamlit + Plotly + scikit-learn.

## 📊 4 Dashboards

| # | Dashboard | Key Metrics | ML Models |
|---|-----------|-------------|-----------|
| 1 | 💳 Business & Revenue | TXN Volume, Fee Revenue, NIM, ROE, ROA, CIR | Revenue Forecast, RF Feature Importance |
| 2 | 👥 Customer 360° | NPS, Churn, LTV/CAC, KYC, Cross-sell | Logistic Regression Churn, K-Means Clustering, Cross-sell Scoring |
| 3 | 🏦 Credit Portfolio | Loan Book, NPA, DPD Buckets, Expected Loss | Gradient Boosting NPA Prediction, NPA Forecasting |
| 4 | 🛡️ Fraud & Compliance | Fraud Volume, AML, KYC, Capital Adequacy | Isolation Forest Anomaly Detection, Random Forest Fraud Classification |

## 📁 Dataset (5 Sheets)
- **Transactions** — 5,000 rows | 6 segments | ₹339Cr volume
- **Customers** — 1,200 rows | NPS, LTV, CAC, Churn scores
- **Loan_Portfolio** — 800 loans | 7 types | ₹217Cr book
- **Fraud_Alerts** — 300 alerts | 8 fraud types
- **Compliance_Risk** — 24 months | 15 regulatory KPIs

## 🚀 Run Locally
\`\`\`bash
pip install -r requirements.txt
streamlit run Home.py
\`\`\`

## ☁️ Deploy Free
1. Push to GitHub
2. Go to share.streamlit.io
3. Main file: **Home.py**
4. Deploy → Share public URL
