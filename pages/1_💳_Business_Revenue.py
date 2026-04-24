import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils import *

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:#050911!important;}
.stTabs [aria-selected='true']{background:#1a1f4a!important;color:#818cf8!important;}
.stTabs [data-baseweb="tab-list"]{background:#080e1e!important;border-color:#0e1a2f!important;}
section[data-testid="stSidebar"]{background:#070c18!important;border-right:1px solid #0e1a2f!important;}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load():
    txn  = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Transactions")
    cust = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Customers")
    comp = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Compliance_Risk")
    txn["Date"] = pd.to_datetime(txn["Date"])
    return txn, cust, comp

df_txn, df_cust, df_comp = load()

# ── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo"><div class="sidebar-logo-text">💳 Revenue</div><div class="sidebar-logo-sub">Business Intelligence</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)
    years    = st.multiselect("Year",    sorted(df_txn["Year"].unique()),    default=sorted(df_txn["Year"].unique()))
    quarters = st.multiselect("Quarter", ["Q1","Q2","Q3","Q4"],              default=["Q1","Q2","Q3","Q4"])
    segments = st.multiselect("Segment", sorted(df_txn["Segment"].unique()), default=sorted(df_txn["Segment"].unique()))
    channels = st.multiselect("Channel", sorted(df_txn["Channel"].unique()), default=sorted(df_txn["Channel"].unique()))

df = df_txn[df_txn["Year"].isin(years)&df_txn["Quarter"].isin(quarters)&df_txn["Segment"].isin(segments)&df_txn["Channel"].isin(channels)].copy()
if df.empty: st.warning("No data."); st.stop()

# ── KPIS ─────────────────────────────────────────────────────
total_vol   = df["Amount"].sum()
fee_rev     = df["Fee_Revenue"].sum()
txn_count   = len(df)
avg_txn     = df["Amount"].mean()
fail_rate   = (df["Status"]=="Failed").mean()*100
fraud_rate  = df["Is_Fraud"].mean()*100
avg_proc    = df["Processing_ms"].mean()
comp_latest = df_comp[df_comp["Year"].isin(years)].tail(1)

nim   = comp_latest["NIM_%"].values[0]   if len(comp_latest) else 0
roe   = comp_latest["ROE_%"].values[0]   if len(comp_latest) else 0
roa   = comp_latest["ROA_%"].values[0]   if len(comp_latest) else 0
cir   = comp_latest["Cost_Income_Ratio"].values[0] if len(comp_latest) else 0
arpu  = df_cust["ARPU_Monthly"].mean()
ltv   = df_cust["LTV"].mean()
cac   = df_cust["CAC"].mean()

def yoy(col):
    if len(years)<2: return None
    ys=sorted(years); c=df[df["Year"]==ys[-1]][col].sum(); p=df[df["Year"]==ys[-2]][col].sum()
    return (c-p)/p*100 if p else None

st.markdown("""<div class="page-hero">
<div class="page-hero-tag">FinSight · Business Intelligence</div>
<div class="page-hero-title">Revenue & Business Performance</div>
<div class="page-hero-sub">Transaction analytics · Fee revenue · Segment P&L · Unit economics · AI forecasting</div>
</div>""", unsafe_allow_html=True)

# Row 1 KPIs
r1 = st.columns(6)
kpi(r1[0],"💰","Transaction Volume",  fmt_inr(total_vol),  f"{txn_count:,} txns",        yoy("Amount"),      "#6366f1")
kpi(r1[1],"📊","Fee Revenue",         fmt_inr(fee_rev),    f"Avg {fmt_inr(avg_txn)}/txn", yoy("Fee_Revenue"), "#10b981")
kpi(r1[2],"📈","Net Interest Margin", f"{nim:.2f}%",       "latest period",               None,               "#f59e0b")
kpi(r1[3],"🏦","Return on Equity",    f"{roe:.1f}%",       f"ROA: {roa:.2f}%",            None,               "#8b5cf6")
kpi(r1[4],"⚙️","Cost-Income Ratio",   f"{cir:.1f}%",       "lower is better",             None,               "#ef4444" if cir>60 else "#10b981")
kpi(r1[5],"👤","Avg ARPU (Monthly)",  fmt_inr(arpu),       f"LTV/CAC: {ltv/cac:.1f}x",   None,               "#14b8a6")
hr()

t1,t2,t3,t4 = st.tabs(["📊 Revenue Deep-Dive","🗂️ Segment & Product","⚡ Operational","🤖 AI Forecast"])

# ═══ TAB 1 ═══════════════════════════════════════════════════
with t1:
    ca, cb = st.columns([3,2])
    with ca:
        section("Monthly Transaction Volume vs Fee Revenue", "#6366f1")
        m = df.groupby(["Year","Month_Number","Month"]).agg(
            Volume=("Amount","sum"), Fees=("Fee_Revenue","sum"), Txns=("TXN_ID","count")
        ).reset_index().sort_values(["Year","Month_Number"])
        m["Period"] = m["Month"].str[:3]+" "+m["Year"].astype(str)
        fig = make_subplots(specs=[[{"secondary_y":True}]])
        for i,yr in enumerate(sorted(m["Year"].unique())):
            sub=m[m["Year"]==yr]
            fig.add_trace(go.Bar(x=sub["Period"],y=sub["Volume"],name=f"Volume {yr}",marker_color=COLORS[i],opacity=0.8,marker_line_width=0),secondary_y=False)
        fig.add_trace(go.Scatter(x=m["Period"],y=m["Fees"],name="Fee Revenue",mode="lines+markers",line=dict(color="#10b981",width=2),marker=dict(size=6,symbol="diamond")),secondary_y=True)
        fig.update_layout(**BASE_LAYOUT,height=300,barmode="group",xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        fig.update_yaxes(title_text="Volume (₹)",secondary_y=False,gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL))
        fig.update_yaxes(title_text="Fee Revenue (₹)",secondary_y=True,showgrid=False,tickfont=dict(size=10,color=TEXT_COL))
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Transaction Status Mix", "#10b981")
        st2=df["Status"].value_counts().reset_index(); st2.columns=["Status","Count"]
        sc={"Completed":"#10b981","Pending":"#6366f1","Failed":"#ef4444","Reversed":"#f59e0b"}
        fig2=px.pie(st2,names="Status",values="Count",hole=0.6,color="Status",color_discrete_map=sc)
        fig2.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)),textfont=dict(size=11))
        fig2.update_layout(paper_bgcolor=CHART_BG,height=200,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig2,use_container_width=True)
        section("Key Ratios", "#f59e0b")
        comp_all = df_comp[df_comp["Year"].isin(years)].sort_values(["Year","Month_Number"])
        for metric, label, good_dir in [("NIM_%","Net Interest Margin",1),("ROE_%","Return on Equity",1),("ROA_%","Return on Assets",1),("Cost_Income_Ratio","Cost-Income Ratio",-1)]:
            v=comp_all[metric].iloc[-1]; prev=comp_all[metric].iloc[-2] if len(comp_all)>1 else v
            delta=v-prev; color="#34d399" if (delta>0)==(good_dir>0) else "#f87171"
            st.markdown(f"""<div style="display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid #0a1020;">
                <span style="font-size:12px;color:#4a5a7a;">{label}</span>
                <div style="display:flex;align-items:center;gap:8px;">
                    <span style="font-size:14px;font-weight:700;color:#d4daf0;">{v:.2f}%</span>
                    <span style="font-size:10px;color:{color};">{"▲" if delta>0 else "▼"} {abs(delta):.2f}</span>
                </div>
            </div>""", unsafe_allow_html=True)

    hr()
    cc, cd = st.columns(2)
    with cc:
        section("Fee Revenue by Channel", "#8b5cf6")
        ch_fee=df.groupby("Channel")["Fee_Revenue"].sum().reset_index().sort_values("Fee_Revenue")
        fig3=px.bar(ch_fee,x="Fee_Revenue",y="Channel",orientation="h",color="Fee_Revenue",
            color_continuous_scale=["#0e1a2f","#8b5cf6"],text=ch_fee["Fee_Revenue"].map(fmt_inr))
        fig3.update_traces(textposition="outside",textfont=dict(size=10))
        fig3.update_layout(**BASE_LAYOUT,height=280,coloraxis_showscale=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Transaction Volume Heatmap (Day × Hour simulation)", "#14b8a6")
        df["DOW"]=df["Date"].dt.day_name().str[:3]
        df["HOD"]=pd.cut(df["Date"].dt.day%(24),bins=6,labels=["0-4","4-8","8-12","12-16","16-20","20-24"])
        heat=df.groupby(["DOW","HOD"])["Amount"].sum().reset_index()
        pivot=heat.pivot(index="DOW",columns="HOD",values="Amount").fillna(0)
        dow_order=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        pivot=pivot.reindex([d for d in dow_order if d in pivot.index])
        fig4=px.imshow(pivot,color_continuous_scale=["#050911","#0e1a2f","#6366f1","#10b981"],aspect="auto")
        fig4.update_layout(paper_bgcolor=CHART_BG,font=dict(family="Inter",color=TEXT_COL),height=280,margin=dict(l=5,r=5,t=5,b=5))
        st.plotly_chart(fig4,use_container_width=True)

    section("NIM, ROE & ROA Trend Over Time", "#6366f1")
    fig5=go.Figure()
    for col2,name2,color2 in [("NIM_%","NIM","#6366f1"),("ROE_%","ROE","#10b981"),("ROA_%","ROA","#f59e0b")]:
        fig5.add_trace(go.Scatter(x=comp_all["Period"],y=comp_all[col2],name=name2,mode="lines+markers",
            line=dict(color=color2,width=2),marker=dict(size=5)))
    fig5.update_layout(**BASE_LAYOUT,height=220,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
    st.plotly_chart(fig5,use_container_width=True)

# ═══ TAB 2 ═══════════════════════════════════════════════════
with t2:
    ca, cb = st.columns(2)
    with ca:
        section("Volume & Fee Revenue by Segment", "#6366f1")
        seg=df.groupby("Segment").agg(Volume=("Amount","sum"),Fees=("Fee_Revenue","sum"),Txns=("TXN_ID","count")).reset_index()
        seg["Fee_Rate"]=seg["Fees"]/seg["Volume"]*100
        fig=px.bar(seg.sort_values("Volume"),x="Volume",y="Segment",orientation="h",color="Fee_Rate",
            color_continuous_scale=["#0e1a2f","#6366f1","#10b981"],
            text=seg.sort_values("Volume")["Volume"].map(fmt_inr),labels={"Volume":"Transaction Volume","Fee_Rate":"Fee Rate %"})
        fig.update_traces(textposition="outside",textfont=dict(size=10))
        fig.update_layout(**BASE_LAYOUT,height=310,coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Revenue per Product (Top 12)", "#10b981")
        prod=df.groupby("Product")["Fee_Revenue"].sum().nlargest(12).reset_index()
        fig2=px.bar(prod.sort_values("Fee_Revenue"),x="Fee_Revenue",y="Product",orientation="h",
            color="Fee_Revenue",color_continuous_scale=["#0e1a2f","#10b981"],
            text=prod.sort_values("Fee_Revenue")["Fee_Revenue"].map(fmt_inr))
        fig2.update_traces(textposition="outside",textfont=dict(size=10))
        fig2.update_layout(**BASE_LAYOUT,height=310,coloraxis_showscale=False)
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("Segment Volume Trend (Monthly)", "#f59e0b")
        st_m=df.groupby(["Month_Number","Segment"])["Amount"].sum().reset_index()
        fig3=px.line(st_m,x="Month_Number",y="Amount",color="Segment",color_discrete_sequence=COLORS,
            labels={"Month_Number":"Month","Amount":"Volume (₹)"})
        fig3.update_traces(line_width=2); fig3.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Customer Tier × Volume Treemap", "#8b5cf6")
        tier=df.groupby(["Customer_Tier","Segment"])["Amount"].sum().reset_index()
        fig4=px.treemap(tier,path=["Customer_Tier","Segment"],values="Amount",
            color="Amount",color_continuous_scale=["#050911","#6366f1","#10b981"])
        fig4.update_layout(paper_bgcolor=CHART_BG,margin=dict(l=0,r=0,t=0,b=0),height=270,coloraxis_showscale=False)
        st.plotly_chart(fig4,use_container_width=True)

    section("Unit Economics: LTV, CAC & ARPU by Segment", "#14b8a6")
    ue=df_cust.groupby("Primary_Segment").agg(LTV=("LTV","mean"),CAC=("CAC","mean"),ARPU=("ARPU_Monthly","mean"),Count=("Customer_ID","count")).reset_index()
    ue["LTV_CAC"]=ue["LTV"]/ue["CAC"]
    fig5=px.scatter(ue,x="CAC",y="LTV",size="ARPU",color="Primary_Segment",color_discrete_sequence=COLORS,
        text="Primary_Segment",size_max=55,labels={"CAC":"Avg CAC (₹)","LTV":"Avg LTV (₹)"})
    fig5.update_traces(textposition="top center",textfont=dict(size=10))
    fig5.update_layout(**BASE_LAYOUT,height=260,showlegend=False)
    st.plotly_chart(fig5,use_container_width=True)

# ═══ TAB 3 ═══════════════════════════════════════════════════
with t3:
    ca, cb = st.columns(2)
    with ca:
        section("Transaction Processing Time Distribution", "#6366f1")
        fig=px.histogram(df,x="Processing_ms",nbins=40,color_discrete_sequence=[COLORS[0]],
            labels={"Processing_ms":"Processing Time (ms)"})
        fig.add_vline(x=df["Processing_ms"].mean(),line_dash="dot",line_color="#f59e0b",
            annotation_text=f"Avg {df['Processing_ms'].mean():.0f}ms",annotation_font_color="#f59e0b")
        fig.add_vline(x=2000,line_dash="dot",line_color="#ef4444",
            annotation_text="2s SLA",annotation_font_color="#ef4444")
        fig.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("System Uptime & API Latency Trend", "#10b981")
        fig2=make_subplots(specs=[[{"secondary_y":True}]])
        fig2.add_trace(go.Scatter(x=comp_all["Period"],y=comp_all["Uptime_%"],name="Uptime %",
            mode="lines+markers",line=dict(color="#10b981",width=2),marker=dict(size=5),fill="tozeroy",
            fillcolor="rgba(16,185,129,0.05)"),secondary_y=False)
        fig2.add_trace(go.Scatter(x=comp_all["Period"],y=comp_all["API_Latency_ms"],name="API Latency (ms)",
            mode="lines+markers",line=dict(color="#f59e0b",width=2),marker=dict(size=5)),secondary_y=True)
        fig2.update_layout(**BASE_LAYOUT,height=270,xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        fig2.update_yaxes(gridcolor=GRID_COL,tickfont=dict(size=10,color=TEXT_COL),secondary_y=False)
        fig2.update_yaxes(showgrid=False,tickfont=dict(size=10,color=TEXT_COL),secondary_y=True)
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("Failed Transaction % by Channel", "#ef4444")
        fail=df.groupby("Channel").apply(lambda x:(x["Status"]=="Failed").mean()*100).reset_index(name="Fail_%")
        fig3=px.bar(fail.sort_values("Fail_%"),x="Fail_%",y="Channel",orientation="h",
            color="Fail_%",color_continuous_scale=["#10b981","#f59e0b","#ef4444"],
            text=fail.sort_values("Fail_%")["Fail_%"].map(lambda x:f"{x:.1f}%"))
        fig3.update_traces(textposition="outside",textfont=dict(size=11))
        fig3.update_layout(**BASE_LAYOUT,height=270,coloraxis_showscale=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("P95 / P99 Processing Latency by Segment", "#8b5cf6")
        lat=df.groupby("Segment")["Processing_ms"].agg(
            P50=lambda x:np.percentile(x,50),
            P95=lambda x:np.percentile(x,95),
            P99=lambda x:np.percentile(x,99),
        ).reset_index()
        fig4=go.Figure()
        for pct,color2 in [("P50",COLORS[0]),("P95",COLORS[2]),("P99",COLORS[3])]:
            fig4.add_trace(go.Bar(x=lat["Segment"],y=lat[pct],name=pct,marker_color=color2,opacity=0.85,marker_line_width=0))
        fig4.update_layout(**BASE_LAYOUT,height=270,barmode="group")
        st.plotly_chart(fig4,use_container_width=True)

# ═══ TAB 4 — AI ═══════════════════════════════════════════════
with t4:
    st.markdown("""<div style="background:linear-gradient(135deg,#0a0d1a,#0d1229);border:1px solid #1a2d4a;border-radius:16px;padding:20px 24px;margin-bottom:20px;">
    <div style="font-size:10px;letter-spacing:2px;color:#2a3a6a;text-transform:uppercase;margin-bottom:6px;">Machine Learning</div>
    <div style="font-size:18px;font-weight:700;color:#e8edf8;">AI Revenue Intelligence</div>
    <div style="font-size:12px;color:#1e2d4a;margin-top:4px;">Fee revenue forecasting · Volume prediction · Revenue driver analysis · Strategic recommendations</div>
    </div>""", unsafe_allow_html=True)

    ca, cb = st.columns(2)
    with ca:
        section("📈 Fee Revenue Forecast — Next 6 Months", "#6366f1")
        mf=df.groupby(["Year","Month_Number"])["Fee_Revenue"].sum().reset_index()
        mf["t"]=(mf["Year"]-mf["Year"].min())*12+mf["Month_Number"]
        mdl=LinearRegression().fit(mf[["t"]].values,mf["Fee_Revenue"].values)
        t_max=mf["t"].max(); ft=np.arange(t_max+1,t_max+7).reshape(-1,1); fc=mdl.predict(ft)
        r2=mdl.score(mf[["t"]].values,mf["Fee_Revenue"].values)
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=mf["t"],y=mf["Fee_Revenue"],mode="lines+markers",name="Actual",
            line=dict(color=COLORS[0],width=2),marker=dict(size=5)))
        fig.add_trace(go.Scatter(x=ft.flatten(),y=fc,mode="lines+markers",name="Forecast",
            line=dict(color="#10b981",width=2,dash="dot"),marker=dict(size=8,symbol="diamond",color="#10b981")))
        fig.add_vrect(x0=t_max+0.5,x1=t_max+6.5,fillcolor="rgba(16,185,129,0.04)",line_width=0)
        fig.update_layout(**BASE_LAYOUT,height=280)
        st.plotly_chart(fig,use_container_width=True)
        st.markdown(f"""<div class="insight-box"><div class="insight-title">📊 FORECAST SUMMARY</div>
            <div class="insight-row"><span class="insight-key">Model</span><span class="insight-val purple">Linear Regression</span></div>
            <div class="insight-row"><span class="insight-key">R² Score</span><span class="insight-val {'green' if r2>0.6 else 'orange'}">{r2:.3f}</span></div>
            <div class="insight-row"><span class="insight-key">Next Month Fee Rev.</span><span class="insight-val green">{fmt_inr(fc[0])}</span></div>
            <div class="insight-row"><span class="insight-key">6-Month Total Forecast</span><span class="insight-val green">{fmt_inr(sum(fc))}</span></div>
            <div class="insight-row"><span class="insight-key">Trend</span><span class="insight-val {'green' if mdl.coef_[0]>0 else 'red'}">{'📈 Growing' if mdl.coef_[0]>0 else '📉 Declining'}</span></div>
        </div>""", unsafe_allow_html=True)

    with cb:
        section("🌲 Revenue Driver Importance (Random Forest)", "#10b981")
        rfd=df[["Segment","Channel","Customer_Tier","Region","Amount","Fee_Revenue"]].copy().dropna()
        for c2 in ["Segment","Channel","Customer_Tier","Region"]: rfd[c2]=LabelEncoder().fit_transform(rfd[c2])
        Xf=rfd.drop("Fee_Revenue",axis=1); yf=rfd["Fee_Revenue"]
        rf=RandomForestRegressor(n_estimators=80,random_state=42,max_depth=7).fit(Xf,yf)
        imp=pd.DataFrame({"Feature":Xf.columns,"Importance":rf.feature_importances_}).sort_values("Importance")
        fig2=px.bar(imp,x="Importance",y="Feature",orientation="h",color="Importance",
            color_continuous_scale=["#0e1a2f","#10b981"],
            text=imp["Importance"].map(lambda x:f"{x:.3f}"))
        fig2.update_traces(textposition="outside",textfont=dict(size=11))
        fig2.update_layout(**BASE_LAYOUT,height=280,coloraxis_showscale=False)
        st.plotly_chart(fig2,use_container_width=True)

    hr()
    section("🎯 AI-Generated Strategic Recommendations", "#f59e0b")
    c1r,c2r,c3r = st.columns(3)
    top_seg=seg.loc[seg["Fees"].idxmax(),"Segment"]
    worst_ch=df.groupby("Channel").apply(lambda x:(x["Status"]=="Failed").mean()).idxmax()
    low_fee_seg=seg.loc[seg["Fee_Rate"].idxmin(),"Segment"]
    with c1r: rec_card("💰 REVENUE","success",f"Expand {top_seg} Volume",f"{top_seg} generates the highest fee revenue. Prioritise product development, partnerships, and marketing in this segment to compound fee income over the next 2 quarters.")
    with c2r: rec_card("⚠️ OPERATIONS","warning",f"Fix Failure Rate on {worst_ch}",f"{worst_ch} has the highest transaction failure rate. Engineering and product teams should audit this channel's integration, fallback logic, and retry mechanisms to reduce drop-off.")
    with c3r: rec_card("📈 PRICING","info",f"Reprice {low_fee_seg} Products",f"{low_fee_seg} has the lowest fee rate in the portfolio. A 15-20% fee revision aligned with market benchmarks could add {fmt_inr(seg.loc[seg['Segment']==low_fee_seg,'Volume'].values[0]*0.002)} in incremental annual revenue.")

st.markdown('<div style="text-align:center;padding:24px 0 8px;color:#0e1a2f;font-size:11px;border-top:1px solid #0a1020;margin-top:24px;">FinSight Analytics Suite · Business & Revenue · Streamlit + Plotly + scikit-learn</div>', unsafe_allow_html=True)
