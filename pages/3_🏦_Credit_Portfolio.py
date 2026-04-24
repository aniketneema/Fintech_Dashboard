import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils import *

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:#050911!important;}
.stTabs [aria-selected='true']{background:#1a0f00!important;color:#fbbf24!important;}
.stTabs [data-baseweb="tab-list"]{background:#080e1e!important;border-color:#0e1a2f!important;}
section[data-testid="stSidebar"]{background:#070c18!important;border-right:1px solid #0e1a2f!important;}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load():
    df = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Loan_Portfolio")
    df["Disbursement_Date"] = pd.to_datetime(df["Disbursement_Date"])
    return df

df_full = load()

with st.sidebar:
    st.markdown('<div class="sidebar-logo"><div class="sidebar-logo-text">🏦 Credit</div><div class="sidebar-logo-sub">Loan Portfolio</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)
    years    = st.multiselect("Year",       sorted(df_full["Year"].unique()),      default=sorted(df_full["Year"].unique()))
    quarters = st.multiselect("Quarter",    ["Q1","Q2","Q3","Q4"],                 default=["Q1","Q2","Q3","Q4"])
    ltypes   = st.multiselect("Loan Type",  sorted(df_full["Loan_Type"].unique()), default=sorted(df_full["Loan_Type"].unique()))
    collat   = st.multiselect("Collateral", ["Secured","Unsecured"],               default=["Secured","Unsecured"])

df = df_full[df_full["Year"].isin(years)&df_full["Quarter"].isin(quarters)&df_full["Loan_Type"].isin(ltypes)&df_full["Collateral"].isin(collat)].copy()
if df.empty: st.warning("No data."); st.stop()

loan_book    = df["Principal"].sum()
outstanding  = df["Outstanding"].sum()
npa_val      = df[df["NPA"]]["Outstanding"].sum()
npa_rate     = npa_val/outstanding*100 if outstanding else 0
avg_rate     = df["Interest_Rate"].mean()
avg_credit   = df["Credit_Score"].mean()
exp_loss     = df["Expected_Loss"].sum()
loans_count  = len(df)
secured_pct  = (df["Collateral"]=="Secured").mean()*100

st.markdown("""<div class="page-hero">
<div class="page-hero-tag">FinSight · Credit Intelligence</div>
<div class="page-hero-title">Credit & Loan Portfolio</div>
<div class="page-hero-sub">Loan book composition · NPA tracking · DPD buckets · Credit risk grading · Expected loss · Delinquency forecasting</div>
</div>""", unsafe_allow_html=True)

c1,c2,c3,c4,c5,c6 = st.columns(6)
kpi(c1,"🏦","Total Loan Book",      fmt_inr(loan_book),   f"{loans_count} loans",          None, "#f59e0b")
kpi(c2,"📊","Outstanding Balance",   fmt_inr(outstanding), f"{outstanding/loan_book*100:.0f}% of book", None, "#6366f1")
kpi(c3,"⚠️","NPA Ratio",             f"{npa_rate:.2f}%",   fmt_inr(npa_val)+" NPA value",  None, "#ef4444" if npa_rate>3 else "#10b981")
kpi(c4,"📉","Expected Loss",         fmt_inr(exp_loss),    f"{exp_loss/loan_book*100:.2f}% of book", None, "#8b5cf6")
kpi(c5,"💳","Avg Interest Rate",     f"{avg_rate:.2f}%",   "weighted avg",                 None, "#f59e0b")
kpi(c6,"⭐","Avg Credit Score",      f"{avg_credit:.0f}",  f"{secured_pct:.0f}% secured",  None, "#10b981" if avg_credit>700 else "#f59e0b")
hr()

t1,t2,t3,t4 = st.tabs(["📊 Portfolio Overview","⚠️ Risk & NPA","📈 Vintage & Trends","🤖 AI Risk Engine"])

# ═══ TAB 1 ═══════════════════════════════════════════════════
with t1:
    ca, cb = st.columns(2)
    with ca:
        section("Loan Book Composition by Type", "#f59e0b")
        ltype=df.groupby("Loan_Type").agg(Principal=("Principal","sum"),Count=("Loan_ID","count"),Avg_Rate=("Interest_Rate","mean")).reset_index()
        fig=px.treemap(ltype,path=["Loan_Type"],values="Principal",color="Avg_Rate",
            color_continuous_scale=["#0e1a2f","#f59e0b","#ef4444"],labels={"Avg_Rate":"Avg Rate %"})
        fig.update_layout(paper_bgcolor=CHART_BG,margin=dict(l=0,r=0,t=0,b=0),height=290,font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("DPD Bucket Distribution", "#ef4444")
        dpd_labels={0:"Current (0 DPD)",1:"SMA (1-30 DPD)",2:"Sub-Standard (31-60)",3:"Doubtful (61-90)",4:"Loss (90+ DPD)"}
        dpd=df["DPD_Bucket"].map(dpd_labels).value_counts().reset_index(); dpd.columns=["DPD","Count"]
        dpd_colors=["#10b981","#84cc16","#f59e0b","#ef4444","#7f1d1d"]
        fig2=px.bar(dpd,x="DPD",y="Count",color="DPD",color_discrete_sequence=dpd_colors,text="Count")
        fig2.update_traces(textposition="outside",textfont=dict(size=11))
        fig2.update_layout(**BASE_LAYOUT,height=290,showlegend=False,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("Loan Book by Region", "#6366f1")
        reg=df.groupby("Region").agg(Principal=("Principal","sum"),NPA=("NPA",lambda x:x.mean()*100)).reset_index()
        fig3=px.bar(reg.sort_values("Principal"),x="Principal",y="Region",orientation="h",
            color="NPA",color_continuous_scale=["#10b981","#f59e0b","#ef4444"],
            text=reg.sort_values("Principal")["Principal"].map(fmt_inr),labels={"NPA":"NPA Rate %"})
        fig3.update_traces(textposition="outside",textfont=dict(size=10))
        fig3.update_layout(**BASE_LAYOUT,height=270,coloraxis_showscale=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Secured vs Unsecured Mix by Loan Type", "#8b5cf6")
        col_mix=df.groupby(["Loan_Type","Collateral"])["Principal"].sum().reset_index()
        fig4=px.bar(col_mix,x="Principal",y="Loan_Type",color="Collateral",orientation="h",
            color_discrete_map={"Secured":"#10b981","Unsecured":"#ef4444"},barmode="stack",
            labels={"Principal":"Principal (₹)"})
        fig4.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig4,use_container_width=True)

# ═══ TAB 2 ═══════════════════════════════════════════════════
with t2:
    ca, cb = st.columns(2)
    with ca:
        section("Risk Grade Distribution (Outstanding)", "#f59e0b")
        rg=df.groupby("Risk_Grade").agg(Outstanding=("Outstanding","sum"),Count=("Loan_ID","count")).reset_index()
        grade_order=["AAA","AA","A","BBB","BB","B","CCC"]
        rg=rg.set_index("Risk_Grade").reindex([g for g in grade_order if g in rg["Risk_Grade"].values]).reset_index()
        grade_cols=["#10b981","#34d399","#84cc16","#fbbf24","#f97316","#ef4444","#7f1d1d"]
        fig=px.bar(rg,x="Risk_Grade",y="Outstanding",color="Risk_Grade",text=rg["Outstanding"].map(fmt_inr),
            color_discrete_sequence=grade_cols)
        fig.update_traces(textposition="outside",textfont=dict(size=10))
        fig.update_layout(**BASE_LAYOUT,height=290,showlegend=False,xaxis_categoryorder="array",xaxis_categoryarray=grade_order)
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Credit Score vs Interest Rate (Risk View)", "#8b5cf6")
        fig2=px.scatter(df.sample(min(500,len(df)),random_state=42),x="Credit_Score",y="Interest_Rate",
            color="NPA_Flag",color_discrete_map={"Standard":"#10b981","NPA":"#ef4444"},
            size="Principal",size_max=18,opacity=0.7,
            labels={"Credit_Score":"Credit Score","Interest_Rate":"Interest Rate %"})
        fig2.add_vline(x=700,line_dash="dot",line_color="#f59e0b",annotation_text="Good Score",annotation_font_color="#f59e0b")
        fig2.update_layout(**BASE_LAYOUT,height=290)
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("NPA Rate by Loan Type", "#ef4444")
        npa_t=df.groupby("Loan_Type").apply(lambda x: x["NPA"].mean()*100).reset_index(name="NPA_Rate")
        fig3=px.bar(npa_t.sort_values("NPA_Rate"),x="NPA_Rate",y="Loan_Type",orientation="h",
            color="NPA_Rate",color_continuous_scale=["#10b981","#f59e0b","#ef4444"],
            text=npa_t.sort_values("NPA_Rate")["NPA_Rate"].map(lambda x:f"{x:.1f}%"))
        fig3.update_traces(textposition="outside",textfont=dict(size=11))
        fig3.add_vline(x=3,line_dash="dot",line_color="#ef4444",annotation_text="3% threshold",annotation_font_color="#ef4444")
        fig3.update_layout(**BASE_LAYOUT,height=270,coloraxis_showscale=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Expected Loss by Risk Grade", "#6366f1")
        el=df.groupby("Risk_Grade")["Expected_Loss"].sum().reset_index()
        el=el.set_index("Risk_Grade").reindex([g for g in grade_order if g in el.index]).reset_index()
        fig4=px.bar(el,x="Risk_Grade",y="Expected_Loss",color="Expected_Loss",
            color_continuous_scale=["#10b981","#f59e0b","#ef4444"],
            text=el["Expected_Loss"].map(fmt_inr))
        fig4.update_traces(textposition="outside",textfont=dict(size=10))
        fig4.update_layout(**BASE_LAYOUT,height=270,coloraxis_showscale=False,xaxis_categoryorder="array",xaxis_categoryarray=grade_order)
        st.plotly_chart(fig4,use_container_width=True)

    section("📋 High-Risk Loans (NPA + High DPD)", "#ef4444")
    hr_loans=df[(df["NPA"])|(df["DPD_Bucket"]>=3)][["Loan_ID","Loan_Type","Region","Principal","Outstanding","Interest_Rate","Credit_Score","DPD_Bucket","Risk_Grade","Expected_Loss","Collateral"]].sort_values("Outstanding",ascending=False).head(20)
    hr_loans["Principal"]=hr_loans["Principal"].map(fmt_inr); hr_loans["Outstanding"]=hr_loans["Outstanding"].map(fmt_inr); hr_loans["Expected_Loss"]=hr_loans["Expected_Loss"].map(fmt_inr)
    st.dataframe(hr_loans,use_container_width=True,height=320)

# ═══ TAB 3 ═══════════════════════════════════════════════════
with t3:
    section("Monthly Disbursement Volume & Count", "#f59e0b")
    disb=df.groupby(["Year","Month_Number","Month"]).agg(Volume=("Principal","sum"),Count=("Loan_ID","count")).reset_index().sort_values(["Year","Month_Number"])
    disb["Period"]=disb["Month"].str[:3]+" "+disb["Year"].astype(str)
    fig=make_subplots(specs=[[{"secondary_y":True}]])
    for i,yr in enumerate(sorted(disb["Year"].unique())):
        sub=disb[disb["Year"]==yr]
        fig.add_trace(go.Bar(x=sub["Period"],y=sub["Volume"],name=f"Volume {yr}",marker_color=COLORS[i],opacity=0.8,marker_line_width=0),secondary_y=False)
    fig.add_trace(go.Scatter(x=disb["Period"],y=disb["Count"],name="# Loans",mode="lines+markers",line=dict(color="#f59e0b",width=2),marker=dict(size=6)),secondary_y=True)
    fig.update_layout(**BASE_LAYOUT,height=270,barmode="group",xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
    fig.update_yaxes(gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL),secondary_y=False)
    fig.update_yaxes(showgrid=False,tickfont=dict(size=10,color=TEXT_COL),secondary_y=True)
    st.plotly_chart(fig,use_container_width=True)

    ca, cb = st.columns(2)
    with ca:
        section("Tenor Distribution by Loan Type", "#6366f1")
        fig2=px.box(df,x="Loan_Type",y="Tenor_Months",color="Loan_Type",color_discrete_sequence=COLORS)
        fig2.update_layout(**BASE_LAYOUT,height=270,showlegend=False,xaxis_tickangle=-20,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig2,use_container_width=True)

    with cb:
        section("Interest Rate Band Distribution", "#8b5cf6")
        df["Rate_Band"]=pd.cut(df["Interest_Rate"],bins=[0,9,12,15,18,25],labels=["<9%","9-12%","12-15%","15-18%",">18%"])
        rb=df["Rate_Band"].value_counts().sort_index().reset_index(); rb.columns=["Band","Count"]
        fig3=px.bar(rb,x="Band",y="Count",color="Band",color_discrete_sequence=COLORS,text="Count")
        fig3.update_traces(textposition="outside",textfont=dict(size=11))
        fig3.update_layout(**BASE_LAYOUT,height=270,showlegend=False)
        st.plotly_chart(fig3,use_container_width=True)

# ═══ TAB 4 — AI ═══════════════════════════════════════════════
with t4:
    st.markdown("""<div style="background:linear-gradient(135deg,#130800,#1a0d00);border:1px solid #3a2000;border-radius:16px;padding:20px 24px;margin-bottom:20px;">
    <div style="font-size:10px;letter-spacing:2px;color:#3a2000;text-transform:uppercase;margin-bottom:6px;">Machine Learning</div>
    <div style="font-size:18px;font-weight:700;color:#e8edf8;">AI Credit Risk Engine</div>
    <div style="font-size:12px;color:#2a1500;margin-top:4px;">NPA prediction · Default probability scoring · Expected loss forecasting · Concentration risk</div>
    </div>""", unsafe_allow_html=True)

    ca, cb = st.columns(2)
    with ca:
        section("🎯 NPA Prediction (Gradient Boosting)", "#ef4444")
        feat=df[["Interest_Rate","Tenor_Months","Credit_Score","Principal","DPD_Bucket","Loan_Type","Collateral","Risk_Grade","NPA"]].copy().dropna()
        for c2 in ["Loan_Type","Collateral","Risk_Grade"]: feat[c2]=LabelEncoder().fit_transform(feat[c2])
        Xf=feat.drop("NPA",axis=1); yf=feat["NPA"].astype(int)
        gb=GradientBoostingClassifier(n_estimators=80,max_depth=4,random_state=42).fit(Xf,yf)
        acc=gb.score(Xf,yf)
        imp=pd.DataFrame({"Feature":Xf.columns,"Importance":gb.feature_importances_}).sort_values("Importance")
        fig=px.bar(imp,x="Importance",y="Feature",orientation="h",color="Importance",
            color_continuous_scale=["#0e1a2f","#ef4444"],
            text=imp["Importance"].map(lambda x:f"{x:.3f}"))
        fig.update_traces(textposition="outside",textfont=dict(size=10))
        fig.update_layout(**BASE_LAYOUT,height=280,coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
        st.markdown(f"""<div class="insight-box"><div class="insight-title">🤖 NPA MODEL SUMMARY</div>
            <div class="insight-row"><span class="insight-key">Model</span><span class="insight-val purple">Gradient Boosting</span></div>
            <div class="insight-row"><span class="insight-key">Accuracy</span><span class="insight-val {'green' if acc>0.85 else 'orange'}">{acc:.1%}</span></div>
            <div class="insight-row"><span class="insight-key">Top NPA Driver</span><span class="insight-val red">{imp.iloc[-1]['Feature']}</span></div>
            <div class="insight-row"><span class="insight-key">Current NPA Rate</span><span class="insight-val {'red' if npa_rate>3 else 'green'}">{npa_rate:.2f}%</span></div>
            <div class="insight-row"><span class="insight-key">Provision Required</span><span class="insight-val orange">{fmt_inr(exp_loss)}</span></div>
        </div>""", unsafe_allow_html=True)

    with cb:
        section("📈 NPA Trend & Forecast", "#f59e0b")
        npa_m=df.groupby(["Year","Month_Number"]).apply(lambda x:x["NPA"].mean()*100).reset_index(name="NPA_Rate")
        npa_m["t"]=(npa_m["Year"]-npa_m["Year"].min())*12+npa_m["Month_Number"]
        mdl2=LinearRegression().fit(npa_m[["t"]].values,npa_m["NPA_Rate"].values)
        t_max=npa_m["t"].max(); ft=np.arange(t_max+1,t_max+7).reshape(-1,1); fc=mdl2.predict(ft)
        fig2=go.Figure()
        fig2.add_trace(go.Scatter(x=npa_m["t"],y=npa_m["NPA_Rate"],mode="lines+markers",name="NPA Rate %",line=dict(color=COLORS[3],width=2),marker=dict(size=5)))
        fig2.add_trace(go.Scatter(x=ft.flatten(),y=np.maximum(fc,0),mode="lines+markers",name="Forecast",line=dict(color="#f59e0b",width=2,dash="dot"),marker=dict(size=8,symbol="diamond",color="#f59e0b")))
        fig2.add_hline(y=3,line_dash="dot",line_color="#ef4444",annotation_text="3% RBI Threshold",annotation_font_color="#ef4444",annotation_font_size=10)
        fig2.add_vrect(x0=t_max+0.5,x1=t_max+6.5,fillcolor="rgba(245,158,11,0.04)",line_width=0)
        fig2.update_layout(**BASE_LAYOUT,height=280,yaxis_title="NPA Rate %")
        st.plotly_chart(fig2,use_container_width=True)
        trend_dir="⚠️ Rising — Requires Action" if mdl2.coef_[0]>0 else "✅ Declining — On Track"
        trend_col="red" if mdl2.coef_[0]>0 else "green"
        st.markdown(f"""<div class="insight-box"><div class="insight-title">📊 NPA FORECAST</div>
            <div class="insight-row"><span class="insight-key">6-Month Projected NPA</span><span class="insight-val {'red' if fc[-1]>3 else 'green'}">{fc[-1]:.2f}%</span></div>
            <div class="insight-row"><span class="insight-key">Trend</span><span class="insight-val {trend_col}">{trend_dir}</span></div>
            <div class="insight-row"><span class="insight-key">Breach Risk (>3%)</span><span class="insight-val {'red' if any(fc>3) else 'green'}">{'⚠️ YES' if any(fc>3) else '✅ No'}</span></div>
        </div>""", unsafe_allow_html=True)

    hr()
    section("🎯 AI-Generated Credit Risk Recommendations", "#f59e0b")
    c1r,c2r,c3r = st.columns(3)
    worst_lt=npa_t.loc[npa_t["NPA_Rate"].idxmax(),"Loan_Type"]
    top_region_npa=df.groupby("Region").apply(lambda x:x["NPA"].mean()*100).idxmax()
    with c1r: rec_card("🚨 CRITICAL","urgent",f"Tighten Underwriting for {worst_lt}",f"{worst_lt} has the highest NPA rate in the portfolio. Immediately raise the minimum credit score threshold, reduce maximum LTV, and add income verification requirements for new originations.")
    with c2r: rec_card("📍 REGIONAL","warning",f"Geographic Concentration: {top_region_npa}",f"{top_region_npa} shows the highest regional NPA rate. Consider reducing single-region exposure limits, increasing collateral requirements for new disbursements, and assigning dedicated recovery officers.")
    with c3r: rec_card("💰 PROVISION","info","Review GNPA Provisioning Coverage",f"With NPA rate at {npa_rate:.2f}% and expected loss of {fmt_inr(exp_loss)}, ensure provisioning coverage ratio exceeds 70%. Stress-test the portfolio for a 200bps rate shock and prepare contingency capital buffers.")

st.markdown('<div style="text-align:center;padding:24px 0 8px;color:#0e1a2f;font-size:11px;border-top:1px solid #0a1020;margin-top:24px;">FinSight Analytics Suite · Credit & Loan Portfolio · Streamlit + Plotly + scikit-learn</div>', unsafe_allow_html=True)
