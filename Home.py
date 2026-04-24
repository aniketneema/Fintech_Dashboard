import streamlit as st

st.set_page_config(page_title="FinSight — Fintech Analytics", page_icon="🏦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif!important;}
.stApp{background:#050911!important;color:#c9d4f0;}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#070c18 0%,#080e1e 100%)!important;border-right:1px solid #0e1a2f!important;}
section[data-testid="stSidebar"] *{color:#4a5a7a!important;font-family:'Inter',sans-serif!important;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding:0!important;max-width:100%!important;}

.hero-wrap{
    min-height:100vh; display:flex; flex-direction:column; align-items:center; justify-content:center;
    padding:60px 40px; position:relative; overflow:hidden;
    background:radial-gradient(ellipse 80% 60% at 50% -10%, rgba(99,102,241,0.12) 0%, transparent 70%),
               radial-gradient(ellipse 40% 40% at 80% 80%, rgba(16,185,129,0.06) 0%, transparent 60%),
               #050911;
}
.hero-glow{
    position:absolute; top:0; left:50%; transform:translateX(-50%);
    width:600px; height:2px;
    background:linear-gradient(90deg,transparent,#6366f1,#10b981,transparent);
}
.hero-tag{
    display:inline-flex;align-items:center;gap:8px;
    font-size:11px;letter-spacing:3px;text-transform:uppercase;color:#4f5faa;font-weight:600;
    border:1px solid #1a2d4a;border-radius:30px;padding:6px 20px;margin-bottom:28px;
    background:rgba(99,102,241,0.05);
}
.hero-title{
    font-size:72px;font-weight:900;line-height:1.0;text-align:center;letter-spacing:-2px;
    background:linear-gradient(135deg,#f1f5f9 0%,#c7d2fe 40%,#6366f1 65%,#10b981 100%);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    margin-bottom:20px;
}
.hero-sub{font-size:18px;color:#3d5080;text-align:center;max-width:580px;line-height:1.8;font-weight:300;margin-bottom:48px;}

.stats-row{display:flex;gap:1px;background:#0e1a2f;border:1px solid #0e1a2f;border-radius:16px;overflow:hidden;margin-bottom:60px;}
.stat{background:#080e1e;padding:28px 40px;text-align:center;flex:1;}
.stat-n{font-size:28px;font-weight:800;letter-spacing:-1px;color:#e8edf8;}
.stat-l{font-size:10px;letter-spacing:2px;text-transform:uppercase;color:#2a3a5a;margin-top:4px;}

.dash-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;max-width:900px;margin:0 auto 48px;}
.dcard{
    background:linear-gradient(145deg,#0a1122 0%,#0d1630 100%);
    border:1px solid #0e1a2f;border-radius:20px;padding:28px 24px;
    position:relative;overflow:hidden;transition:all 0.3s;cursor:pointer;
}
.dcard:hover{border-color:#1a2d4a;box-shadow:0 0 40px rgba(99,102,241,0.07);transform:translateY(-2px);}
.dcard-accent{position:absolute;top:0;left:0;right:0;height:2px;border-radius:20px 20px 0 0;}
.dcard-num{position:absolute;top:20px;right:24px;font-size:48px;font-weight:900;opacity:0.04;color:#fff;font-family:'Inter';}
.dcard-icon{font-size:32px;margin-bottom:14px;}
.dcard-title{font-size:17px;font-weight:700;color:#d4daf0;margin-bottom:6px;letter-spacing:-0.3px;}
.dcard-desc{font-size:12px;color:#2a3a5a;line-height:1.7;}
.dcard-tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:16px;}
.dtag{font-size:9px;letter-spacing:0.8px;padding:3px 10px;border-radius:20px;font-weight:600;text-transform:uppercase;}

.footer-bar{
    text-align:center;padding:20px;font-size:11px;color:#111d33;
    border-top:1px solid #0a1020;letter-spacing:0.5px;
}

/* Sidebar */
.sidebar-logo{text-align:center;padding:24px 0 18px;border-bottom:1px solid #0e1a2f;margin-bottom:16px;}
.sidebar-logo-text{font-size:18px;font-weight:800;color:#e8edf8;letter-spacing:-0.5px;}
.sidebar-logo-sub{font-size:9px;letter-spacing:2.5px;color:#1a2d4a;text-transform:uppercase;margin-top:3px;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""<div class="sidebar-logo">
        <div class="sidebar-logo-text">🏦 FinSight</div>
        <div class="sidebar-logo-sub">Fintech Analytics Suite</div>
    </div>
    <div style="font-size:11px;color:#1a2d4a;padding:8px 4px;line-height:1.8;">
        Navigate using the pages below. All dashboards share the same underlying dataset covering 2023–2024.
    </div>""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-wrap">
<div class="hero-glow"></div>

<div class="hero-tag">🏦 Financial Services & Fintech</div>
<div class="hero-title">FinSight<br>Analytics Suite</div>
<div class="hero-sub">Enterprise-grade fintech intelligence. Four specialized dashboards covering every dimension of modern financial services — built to impress investors, boards, and clients.</div>

<div class="stats-row">
  <div class="stat"><div class="stat-n">₹339Cr</div><div class="stat-l">Transaction Volume</div></div>
  <div class="stat"><div class="stat-n">₹217Cr</div><div class="stat-l">Loan Book</div></div>
  <div class="stat"><div class="stat-n">1,200</div><div class="stat-l">Customers</div></div>
  <div class="stat"><div class="stat-n">5,000+</div><div class="stat-l">Transactions</div></div>
  <div class="stat"><div class="stat-n">300</div><div class="stat-l">Fraud Alerts</div></div>
</div>

<div class="dash-grid">

  <div class="dcard">
    <div class="dcard-accent" style="background:linear-gradient(90deg,#6366f1,#818cf8);"></div>
    <div class="dcard-num">01</div>
    <div class="dcard-icon">💳</div>
    <div class="dcard-title">Business & Revenue Intelligence</div>
    <div class="dcard-desc">Transaction volumes, fee revenue, segment P&L, ARPU, customer LTV/CAC, NIM, ROE/ROA and growth forecasting.</div>
    <div class="dcard-tags">
      <span class="dtag" style="background:rgba(99,102,241,0.15);color:#818cf8;">Revenue</span>
      <span class="dtag" style="background:rgba(99,102,241,0.15);color:#818cf8;">LTV/CAC</span>
      <span class="dtag" style="background:rgba(99,102,241,0.15);color:#818cf8;">ARPU</span>
      <span class="dtag" style="background:rgba(99,102,241,0.15);color:#818cf8;">NIM</span>
    </div>
  </div>

  <div class="dcard">
    <div class="dcard-accent" style="background:linear-gradient(90deg,#10b981,#34d399);"></div>
    <div class="dcard-num">02</div>
    <div class="dcard-icon">👥</div>
    <div class="dcard-title">Customer 360 & Growth</div>
    <div class="dcard-desc">Acquisition, NPS, churn prediction, cohort retention, KYC status, product cross-sell, RFM segmentation and lifetime value.</div>
    <div class="dcard-tags">
      <span class="dtag" style="background:rgba(16,185,129,0.15);color:#34d399;">NPS</span>
      <span class="dtag" style="background:rgba(16,185,129,0.15);color:#34d399;">Churn</span>
      <span class="dtag" style="background:rgba(16,185,129,0.15);color:#34d399;">Cohorts</span>
      <span class="dtag" style="background:rgba(16,185,129,0.15);color:#34d399;">Cross-sell</span>
    </div>
  </div>

  <div class="dcard">
    <div class="dcard-accent" style="background:linear-gradient(90deg,#f59e0b,#fbbf24);"></div>
    <div class="dcard-num">03</div>
    <div class="dcard-icon">🏦</div>
    <div class="dcard-title">Credit & Loan Portfolio</div>
    <div class="dcard-desc">Loan book composition, NPA tracking, DPD buckets, credit risk grading, expected loss, vintage analysis and delinquency forecasting.</div>
    <div class="dcard-tags">
      <span class="dtag" style="background:rgba(245,158,11,0.15);color:#fbbf24;">NPA</span>
      <span class="dtag" style="background:rgba(245,158,11,0.15);color:#fbbf24;">DPD</span>
      <span class="dtag" style="background:rgba(245,158,11,0.15);color:#fbbf24;">Credit Risk</span>
      <span class="dtag" style="background:rgba(245,158,11,0.15);color:#fbbf24;">Expected Loss</span>
    </div>
  </div>

  <div class="dcard">
    <div class="dcard-accent" style="background:linear-gradient(90deg,#ef4444,#f87171);"></div>
    <div class="dcard-num">04</div>
    <div class="dcard-icon">🛡️</div>
    <div class="dcard-title">Fraud, Risk & Compliance</div>
    <div class="dcard-desc">Fraud pattern detection, AML alerts, SAR filings, KYC compliance, regulatory breach tracking, capital adequacy and operational risk.</div>
    <div class="dcard-tags">
      <span class="dtag" style="background:rgba(239,68,68,0.15);color:#f87171;">AML</span>
      <span class="dtag" style="background:rgba(239,68,68,0.15);color:#f87171;">Fraud</span>
      <span class="dtag" style="background:rgba(239,68,68,0.15);color:#f87171;">KYC</span>
      <span class="dtag" style="background:rgba(239,68,68,0.15);color:#f87171;">Compliance</span>
    </div>
  </div>
</div>

<div style="font-size:12px;color:#1a2d4a;letter-spacing:0.5px;">👈 Use the sidebar to navigate between dashboards</div>
</div>
""", unsafe_allow_html=True)
