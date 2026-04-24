import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.linear_model import LinearRegression
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils import *

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:#050911!important;}
.stTabs [aria-selected='true']{background:#2d0707!important;color:#f87171!important;}
.stTabs [data-baseweb="tab-list"]{background:#080e1e!important;border-color:#0e1a2f!important;}
section[data-testid="stSidebar"]{background:#070c18!important;border-right:1px solid #0e1a2f!important;}
.metric-live{
    display:flex;align-items:center;gap:10px;background:#0d1220;
    border:1px solid #1a0505;border-left:3px solid #ef4444;
    border-radius:10px;padding:10px 16px;margin-bottom:8px;
}
.live-dot{width:8px;height:8px;border-radius:50%;background:#ef4444;animation:pulse 1.5s infinite;}
@keyframes pulse{0%,100%{opacity:1;}50%{opacity:0.3;}}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load():
    fraud = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Fraud_Alerts")
    txn   = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Transactions")
    comp  = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Compliance_Risk")
    fraud["Date"] = pd.to_datetime(fraud["Date"])
    txn["Date"]   = pd.to_datetime(txn["Date"])
    return fraud, txn, comp

df_fraud, df_txn, df_comp = load()

with st.sidebar:
    st.markdown('<div class="sidebar-logo"><div class="sidebar-logo-text">🛡️ Risk</div><div class="sidebar-logo-sub">Fraud & Compliance</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)
    years   = st.multiselect("Year",         sorted(df_fraud["Year"].unique()),      default=sorted(df_fraud["Year"].unique()))
    f_types = st.multiselect("Fraud Type",   sorted(df_fraud["Fraud_Type"].unique()),default=sorted(df_fraud["Fraud_Type"].unique()))
    regions = st.multiselect("Region",       sorted(df_fraud["Region"].unique()),    default=sorted(df_fraud["Region"].unique()))
    status  = st.multiselect("Alert Status", sorted(df_fraud["Status"].unique()),    default=sorted(df_fraud["Status"].unique()))

fraud = df_fraud[df_fraud["Year"].isin(years)&df_fraud["Fraud_Type"].isin(f_types)&df_fraud["Region"].isin(regions)&df_fraud["Status"].isin(status)].copy()
txn   = df_txn[df_txn["Year"].isin(years)].copy()
comp  = df_comp[df_comp["Year"].isin(years)].sort_values(["Year","Month_Number"])

total_fraud_amt  = fraud["Amount"].sum()
confirmed        = (fraud["Status"]=="Confirmed").sum()
conf_rate        = confirmed/len(fraud)*100 if len(fraud) else 0
recovered        = fraud["Amount_Recovered"].sum()
recovery_rate    = recovered/total_fraud_amt*100 if total_fraud_amt else 0
avg_resp         = fraud["Response_Hours"].mean()
sar_count        = fraud["SAR_Filed"].sum()
fraud_txn_rate   = txn["Is_Fraud"].mean()*100
avg_kyc          = comp["KYC_Completion_%"].mean()
avg_audit        = comp["Audit_Score"].mean()
avg_uptime       = comp["Uptime_%"].mean()
latest           = comp.iloc[-1]

st.markdown("""<div class="page-hero">
<div class="page-hero-tag" style="color:#4a0505;border-color:#3a0505;">FinSight · Risk & Compliance Intelligence</div>
<div class="page-hero-title">Fraud, Risk & Compliance</div>
<div class="page-hero-sub">Real-time fraud monitoring · AML alerts · KYC compliance · Regulatory adherence · Capital adequacy · Operational risk</div>
</div>""", unsafe_allow_html=True)

c1,c2,c3,c4,c5,c6 = st.columns(6)
kpi(c1,"🚨","Fraud Volume",         fmt_inr(total_fraud_amt), f"{len(fraud)} alerts",        None, "#ef4444")
kpi(c2,"✅","Confirmed Fraud Rate",  f"{conf_rate:.1f}%",      f"{confirmed} confirmed",     None, "#ef4444" if conf_rate>50 else "#f59e0b")
kpi(c3,"💰","Amount Recovered",      fmt_inr(recovered),       f"{recovery_rate:.1f}% recovery",None,"#10b981" if recovery_rate>30 else "#f59e0b")
kpi(c4,"⏱️","Avg Response Time",     f"{avg_resp:.1f}h",        f"{sar_count} SARs filed",   None, "#f59e0b" if avg_resp>24 else "#10b981")
kpi(c5,"📋","KYC Completion",        f"{avg_kyc:.1f}%",         f"Audit: {avg_audit:.0f}/100",None,"#10b981" if avg_kyc>90 else "#ef4444")
kpi(c6,"⚡","System Uptime",         f"{avg_uptime:.2f}%",      f"Failed TXN: {latest['Failed_TXN_%']:.1f}%",None,"#10b981" if avg_uptime>99.5 else "#ef4444")
hr()

t1,t2,t3,t4 = st.tabs(["🚨 Fraud Analytics","📋 AML & Compliance","⚡ Operational Risk","🤖 AI Detection"])

# ═══ TAB 1 ═══════════════════════════════════════════════════
with t1:
    ca, cb = st.columns([2,1])
    with ca:
        section("Fraud Alerts Over Time (Volume & Amount)", "#ef4444")
        fm=fraud.groupby(["Year","Month_Number","Month"]).agg(Amount=("Amount","sum"),Alerts=("Alert_ID","count")).reset_index().sort_values(["Year","Month_Number"])
        fm["Period"]=fm["Month"].str[:3]+" "+fm["Year"].astype(str)
        fig=make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Bar(x=fm["Period"],y=fm["Amount"],name="Fraud Amount",marker_color="#ef4444",opacity=0.75,marker_line_width=0),secondary_y=False)
        fig.add_trace(go.Scatter(x=fm["Period"],y=fm["Alerts"],name="# Alerts",mode="lines+markers",line=dict(color="#f59e0b",width=2),marker=dict(size=6)),secondary_y=True)
        fig.update_layout(**BASE_LAYOUT,height=290,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        fig.update_yaxes(gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL),secondary_y=False)
        fig.update_yaxes(showgrid=False,tickfont=dict(size=10,color=TEXT_COL),secondary_y=True)
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Alert Status Breakdown", "#f59e0b")
        fs=fraud["Status"].value_counts().reset_index(); fs.columns=["Status","Count"]
        fsm={"Confirmed":"#ef4444","Under Review":"#f59e0b","False Positive":"#10b981","Recovered":"#6366f1"}
        fig2=px.pie(fs,names="Status",values="Count",hole=0.58,color="Status",color_discrete_map=fsm)
        fig2.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)),textfont=dict(size=11))
        fig2.update_layout(paper_bgcolor=CHART_BG,height=200,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig2,use_container_width=True)

        section("Live Alerts", "#ef4444")
        recent=fraud.sort_values("Date",ascending=False).head(4)
        for _,row in recent.iterrows():
            st.markdown(f"""<div class="metric-live">
                <div class="live-dot"></div>
                <div>
                    <div style="font-size:12px;font-weight:600;color:#d4daf0;">{row['Fraud_Type']}</div>
                    <div style="font-size:10px;color:#4a5a7a;">{row['Region']} · {fmt_inr(row['Amount'])} · {row['Status']}</div>
                </div>
            </div>""", unsafe_allow_html=True)

    hr()
    cc, cd = st.columns(2)
    with cc:
        section("Fraud Type Analysis (Amount vs Frequency)", "#8b5cf6")
        ft=fraud.groupby("Fraud_Type").agg(Amount=("Amount","sum"),Count=("Alert_ID","count"),Recovery=("Amount_Recovered","sum")).reset_index()
        ft["Recovery_Rate"]=ft["Recovery"]/ft["Amount"]*100
        fig3=px.scatter(ft,x="Count",y="Amount",size="Recovery_Rate",color="Fraud_Type",
            color_discrete_sequence=COLORS,text="Fraud_Type",size_max=40,
            labels={"Count":"# Alerts","Amount":"Total Amount (₹)"})
        fig3.update_traces(textposition="top center",textfont=dict(size=9))
        fig3.update_layout(**BASE_LAYOUT,height=300,showlegend=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Risk Score Distribution (Fraud vs Normal)", "#14b8a6")
        txn["Fraud_Label"]=txn["Is_Fraud"].map({True:"Fraud",False:"Normal"})
        fig4=px.histogram(txn,x="Risk_Score",color="Fraud_Label",nbins=40,
            color_discrete_map={"Fraud":"#ef4444","Normal":"#10b981"},
            barmode="overlay",opacity=0.7,labels={"Risk_Score":"ML Risk Score"})
        fig4.add_vline(x=0.65,line_dash="dot",line_color="#f59e0b",annotation_text="Alert Threshold",annotation_font_color="#f59e0b")
        fig4.update_layout(**BASE_LAYOUT,height=300)
        st.plotly_chart(fig4,use_container_width=True)

    section("Response Time Distribution by Fraud Type", "#6366f1")
    fig5=px.box(fraud,x="Fraud_Type",y="Response_Hours",color="Fraud_Type",
        color_discrete_sequence=COLORS,labels={"Response_Hours":"Response Time (hours)"})
    fig5.add_hline(y=24,line_dash="dot",line_color="#f59e0b",annotation_text="24h SLA",annotation_font_color="#f59e0b")
    fig5.update_layout(**BASE_LAYOUT,height=240,showlegend=False,xaxis_tickangle=-20,xaxis_tickfont=dict(size=9))
    st.plotly_chart(fig5,use_container_width=True)

# ═══ TAB 2 ═══════════════════════════════════════════════════
with t2:
    ca, cb = st.columns(2)
    with ca:
        section("AML Alerts & Clearance Rate Over Time", "#f59e0b")
        fig=make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Bar(x=comp["Period"],y=comp["AML_Alerts"],name="AML Alerts",marker_color=COLORS[3],opacity=0.75,marker_line_width=0),secondary_y=False)
        fig.add_trace(go.Scatter(x=comp["Period"],y=comp["AML_Cleared_%"],name="Cleared %",mode="lines+markers",line=dict(color="#10b981",width=2),marker=dict(size=5)),secondary_y=True)
        fig.update_layout(**BASE_LAYOUT,height=270,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        fig.update_yaxes(gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL),secondary_y=False)
        fig.update_yaxes(showgrid=False,tickfont=dict(size=10,color=TEXT_COL),secondary_y=True,range=[50,100])
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("KYC Completion & Audit Score Trend", "#6366f1")
        fig2=go.Figure()
        fig2.add_trace(go.Scatter(x=comp["Period"],y=comp["KYC_Completion_%"],name="KYC Completion %",
            fill="tozeroy",mode="lines+markers",line=dict(color="#6366f1",width=2),fillcolor="rgba(99,102,241,0.07)",marker=dict(size=5)))
        fig2.add_trace(go.Scatter(x=comp["Period"],y=comp["Audit_Score"],name="Audit Score",
            mode="lines+markers",line=dict(color="#10b981",width=2,dash="dot"),marker=dict(size=5)))
        fig2.add_hline(y=90,line_dash="dot",line_color="#f59e0b",annotation_text="90% KYC Target",annotation_font_color="#f59e0b",annotation_font_size=10)
        fig2.update_layout(**BASE_LAYOUT,height=270,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("SAR Filings & Regulatory Breaches", "#ef4444")
        fig3=go.Figure()
        fig3.add_trace(go.Bar(x=comp["Period"],y=comp["SAR_Filed"],name="SARs Filed",marker_color="#8b5cf6",opacity=0.85,marker_line_width=0))
        fig3.add_trace(go.Scatter(x=comp["Period"],y=comp["Reg_Breaches"],name="Reg Breaches",mode="lines+markers",line=dict(color="#ef4444",width=2),marker=dict(size=7)))
        fig3.update_layout(**BASE_LAYOUT,height=260,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Capital Adequacy Ratio Trend", "#10b981")
        fig4=go.Figure()
        fig4.add_trace(go.Scatter(x=comp["Period"],y=comp["Capital_Adequacy_%"],fill="tozeroy",mode="lines+markers",
            line=dict(color="#10b981",width=2),fillcolor="rgba(16,185,129,0.07)",marker=dict(size=5),name="CAR %"))
        fig4.add_hline(y=15,line_dash="dot",line_color="#f59e0b",annotation_text="RBI Min 15%",annotation_font_color="#f59e0b",annotation_font_size=10)
        fig4.add_hline(y=10,line_dash="dot",line_color="#ef4444",annotation_text="Basel III 10%",annotation_font_color="#ef4444",annotation_font_size=10)
        fig4.update_layout(**BASE_LAYOUT,height=260,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig4,use_container_width=True)

    section("📊 Compliance Scorecard", "#14b8a6")
    scorecard_data={
        "KYC Completion %":        (comp["KYC_Completion_%"].iloc[-1],90,">="),
        "AML Clearance %":         (comp["AML_Cleared_%"].iloc[-1],85,">="),
        "Audit Score":             (comp["Audit_Score"].iloc[-1],80,">="),
        "Capital Adequacy %":      (comp["Capital_Adequacy_%"].iloc[-1],15,">="),
        "System Uptime %":         (comp["Uptime_%"].iloc[-1],99.5,">="),
        "Failed TXN %":            (comp["Failed_TXN_%"].iloc[-1],2,"<="),
        "Regulatory Breaches":     (comp["Reg_Breaches"].iloc[-1],2,"<="),
        "Data Incidents":          (comp["Data_Incidents"].iloc[-1],1,"<="),
    }
    cols_sc = st.columns(4)
    for i,(metric,(val,threshold,direction)) in enumerate(scorecard_data.items()):
        passing = val>=threshold if direction==">=" else val<=threshold
        color = "#10b981" if passing else "#ef4444"
        icon  = "✅" if passing else "❌"
        with cols_sc[i%4]:
            st.markdown(f"""<div style="background:#0a0e1a;border:1px solid {'#0d3320' if passing else '#2d0707'};border-radius:12px;padding:16px;margin-bottom:10px;text-align:center;">
                <div style="font-size:20px;">{icon}</div>
                <div style="font-size:11px;color:#3d5080;margin:4px 0;">{metric}</div>
                <div style="font-size:20px;font-weight:800;color:{color};">{val:.1f}{'%' if '%' in metric else ''}</div>
                <div style="font-size:10px;color:#1e2d4a;">Target: {direction}{threshold}</div>
            </div>""", unsafe_allow_html=True)

# ═══ TAB 3 ═══════════════════════════════════════════════════
with t3:
    ca, cb = st.columns(2)
    with ca:
        section("System Uptime & API Latency", "#10b981")
        fig=make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Scatter(x=comp["Period"],y=comp["Uptime_%"],name="Uptime %",fill="tozeroy",
            mode="lines+markers",line=dict(color="#10b981",width=2),fillcolor="rgba(16,185,129,0.07)",marker=dict(size=5)),secondary_y=False)
        fig.add_trace(go.Scatter(x=comp["Period"],y=comp["API_Latency_ms"],name="API Latency ms",
            mode="lines+markers",line=dict(color="#8b5cf6",width=2),marker=dict(size=5)),secondary_y=True)
        fig.add_hline(y=99.9,line_dash="dot",line_color="#10b981",annotation_text="99.9% SLA",annotation_font_color="#10b981",annotation_font_size=9,secondary_y=False)
        fig.update_layout(**BASE_LAYOUT,height=270,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        fig.update_yaxes(gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL),secondary_y=False,range=[98.5,100])
        fig.update_yaxes(showgrid=False,tickfont=dict(size=10,color=TEXT_COL),secondary_y=True)
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Cost-Income Ratio Trend", "#f59e0b")
        fig2=go.Figure()
        fig2.add_trace(go.Scatter(x=comp["Period"],y=comp["Cost_Income_Ratio"],fill="tozeroy",mode="lines+markers",
            line=dict(color="#f59e0b",width=2),fillcolor="rgba(245,158,11,0.07)",marker=dict(size=5),name="C/I Ratio %"))
        fig2.add_hline(y=50,line_dash="dot",line_color="#10b981",annotation_text="World-class <50%",annotation_font_color="#10b981",annotation_font_size=10)
        fig2.add_hline(y=65,line_dash="dot",line_color="#ef4444",annotation_text="Concern >65%",annotation_font_color="#ef4444",annotation_font_size=10)
        fig2.update_layout(**BASE_LAYOUT,height=270,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig2,use_container_width=True)

    section("Data Incidents & Failed Transaction Rate", "#ef4444")
    cc2, cd2 = st.columns(2)
    with cc2:
        fig3=px.bar(comp,x="Period",y="Data_Incidents",color="Data_Incidents",
            color_continuous_scale=["#10b981","#f59e0b","#ef4444"],text="Data_Incidents")
        fig3.update_traces(textposition="outside",textfont=dict(size=10))
        fig3.update_layout(**BASE_LAYOUT,height=240,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9),coloraxis_showscale=False)
        st.plotly_chart(fig3,use_container_width=True)
    with cd2:
        fig4=go.Figure(); fig4.add_trace(go.Scatter(x=comp["Period"],y=comp["Failed_TXN_%"],fill="tozeroy",mode="lines+markers",
            line=dict(color="#ef4444",width=2),fillcolor="rgba(239,68,68,0.07)",marker=dict(size=5),name="Failed TXN %"))
        fig4.add_hline(y=2,line_dash="dot",line_color="#f59e0b",annotation_text="2% Threshold",annotation_font_color="#f59e0b",annotation_font_size=10)
        fig4.update_layout(**BASE_LAYOUT,height=240,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig4,use_container_width=True)

# ═══ TAB 4 — AI ═══════════════════════════════════════════════
with t4:
    st.markdown("""<div style="background:linear-gradient(135deg,#0d0505,#150707);border:1px solid #3a0505;border-radius:16px;padding:20px 24px;margin-bottom:20px;">
    <div style="font-size:10px;letter-spacing:2px;color:#3a0505;text-transform:uppercase;margin-bottom:6px;">Machine Learning</div>
    <div style="font-size:18px;font-weight:700;color:#e8edf8;">AI Fraud & Risk Detection</div>
    <div style="font-size:12px;color:#2a0505;margin-top:4px;">Isolation Forest anomaly detection · Random Forest fraud classification · Compliance score forecasting · Risk recommendations</div>
    </div>""", unsafe_allow_html=True)

    ca, cb = st.columns(2)
    with ca:
        section("🔍 Anomaly Detection on Transactions (Isolation Forest)", "#ef4444")
        txn_feat=txn[["Amount","Risk_Score","Processing_ms"]].dropna()
        iso=IsolationForest(contamination=0.05,random_state=42).fit(txn_feat)
        txn2=txn.dropna(subset=["Amount","Risk_Score","Processing_ms"]).copy()
        txn2["Anomaly"]=iso.predict(txn_feat)
        txn2["Label"]=txn2["Anomaly"].map({1:"Normal",-1:"Anomaly"})
        fig=px.scatter(txn2.sample(min(800,len(txn2)),random_state=42),
            x="Amount",y="Risk_Score",color="Label",symbol="Label",
            color_discrete_map={"Normal":COLORS[0],"Anomaly":"#ef4444"},
            opacity=0.65,size_max=8,
            labels={"Amount":"Transaction Amount","Risk_Score":"ML Risk Score"})
        fig.add_hline(y=0.65,line_dash="dot",line_color="#f59e0b",annotation_text="Risk Threshold",annotation_font_color="#f59e0b",annotation_font_size=10)
        fig.update_layout(**BASE_LAYOUT,height=300)
        st.plotly_chart(fig,use_container_width=True)
        n_anom=len(txn2[txn2["Label"]=="Anomaly"])
        st.markdown(f"""<div class="insight-box"><div class="insight-title">🚨 ANOMALY DETECTION RESULTS</div>
            <div class="insight-row"><span class="insight-key">Model</span><span class="insight-val purple">Isolation Forest</span></div>
            <div class="insight-row"><span class="insight-key">Transactions Scanned</span><span class="insight-val">{len(txn2):,}</span></div>
            <div class="insight-row"><span class="insight-key">Anomalies Flagged</span><span class="insight-val red">{n_anom:,} ({n_anom/len(txn2)*100:.1f}%)</span></div>
            <div class="insight-row"><span class="insight-key">Est. Fraud Exposure</span><span class="insight-val red">{fmt_inr(txn2[txn2['Label']=='Anomaly']['Amount'].sum()*0.05)}</span></div>
        </div>""", unsafe_allow_html=True)

    with cb:
        section("🌲 Fraud Classification (Random Forest)", "#f59e0b")
        f_feat=txn[["Amount","Risk_Score","Processing_ms","Segment","Channel","Is_Fraud"]].dropna().copy()
        for c2 in ["Segment","Channel"]: f_feat[c2]=LabelEncoder().fit_transform(f_feat[c2])
        Xfr=f_feat.drop("Is_Fraud",axis=1); yfr=f_feat["Is_Fraud"].astype(int)
        rf=RandomForestClassifier(n_estimators=80,random_state=42,max_depth=6,class_weight="balanced").fit(Xfr,yfr)
        acc=rf.score(Xfr,yfr)
        imp=pd.DataFrame({"Feature":Xfr.columns,"Importance":rf.feature_importances_}).sort_values("Importance")
        fig2=px.bar(imp,x="Importance",y="Feature",orientation="h",color="Importance",
            color_continuous_scale=["#0e1a2f","#f59e0b"],
            text=imp["Importance"].map(lambda x:f"{x:.3f}"))
        fig2.update_traces(textposition="outside",textfont=dict(size=10))
        fig2.update_layout(**BASE_LAYOUT,height=230,coloraxis_showscale=False)
        st.plotly_chart(fig2,use_container_width=True)
        st.markdown(f"""<div class="insight-box"><div class="insight-title">🤖 FRAUD CLASSIFIER RESULTS</div>
            <div class="insight-row"><span class="insight-key">Model</span><span class="insight-val purple">Random Forest (balanced)</span></div>
            <div class="insight-row"><span class="insight-key">Accuracy</span><span class="insight-val {'green' if acc>0.85 else 'orange'}">{acc:.1%}</span></div>
            <div class="insight-row"><span class="insight-key">Top Feature</span><span class="insight-val orange">{imp.iloc[-1]['Feature']}</span></div>
            <div class="insight-row"><span class="insight-key">Live Fraud Rate</span><span class="insight-val red">{fraud_txn_rate:.2f}%</span></div>
        </div>""", unsafe_allow_html=True)

    hr()
    section("📈 Compliance Score Forecast & KYC Projection", "#6366f1")
    cc2, cd2 = st.columns(2)
    for (metric_col,label,color2), col_use in zip(
        [("KYC_Completion_%","KYC Completion %","#6366f1"),("Audit_Score","Audit Score","#10b981")],
        [cc2,cd2]
    ):
        with col_use:
            series=comp[["Year","Month_Number",metric_col]].copy()
            series["t"]=(series["Year"]-series["Year"].min())*12+series["Month_Number"]
            mdl3=LinearRegression().fit(series[["t"]].values,series[metric_col].values)
            t_max=series["t"].max(); ft=np.arange(t_max+1,t_max+5).reshape(-1,1); fc3=mdl3.predict(ft)
            fig3=go.Figure()
            fig3.add_trace(go.Scatter(x=series["t"],y=series[metric_col],mode="lines+markers",name="Actual",line=dict(color=color2,width=2),marker=dict(size=5)))
            fig3.add_trace(go.Scatter(x=ft.flatten(),y=fc3,mode="lines+markers",name="Forecast",line=dict(color="#f59e0b",width=2,dash="dot"),marker=dict(size=7,symbol="diamond",color="#f59e0b")))
            fig3.update_layout(**BASE_LAYOUT,height=230,title=dict(text=label,font=dict(size=13,color="#d4daf0"),x=0))
            st.plotly_chart(fig3,use_container_width=True)

    hr()
    section("🎯 AI-Generated Risk & Compliance Recommendations", "#ef4444")
    c1r,c2r,c3r = st.columns(3)
    top_fraud_type=fraud.groupby("Fraud_Type")["Amount"].sum().idxmax()
    slow_response=fraud[fraud["Response_Hours"]>24]
    with c1r: rec_card("🚨 FRAUD","urgent",f"Strengthen Controls vs {top_fraud_type}",f"'{top_fraud_type}' represents the largest fraud exposure in your portfolio. Implement ML-based real-time scoring, add step-up authentication for high-risk transactions, and review merchant onboarding procedures.")
    with c2r: rec_card("⏱️ RESPONSE","warning",f"Accelerate Alert Response Time",f"{len(slow_response)} alerts ({len(slow_response)/len(fraud)*100:.0f}%) exceeded the 24-hour SLA. Automate Level-1 triage with ML pre-screening, set escalation workflows, and ensure 24/7 fraud analyst coverage.")
    with c3r: rec_card("📋 COMPLIANCE","info","Boost KYC Completion Rate",f"KYC completion at {avg_kyc:.1f}% is below the 95% best-practice benchmark. Deploy automated re-KYC via Digital Locker, WhatsApp nudges, and in-app prompts. Prioritise Platinum and Gold tier customers first for revenue protection.")

st.markdown('<div style="text-align:center;padding:24px 0 8px;color:#0e1a2f;font-size:11px;border-top:1px solid #0a1020;margin-top:24px;">FinSight Analytics Suite · Fraud, Risk & Compliance · Streamlit + Plotly + scikit-learn</div>', unsafe_allow_html=True)
