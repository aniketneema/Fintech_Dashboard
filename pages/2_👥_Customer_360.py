import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils import *

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:#050911!important;}
.stTabs [aria-selected='true']{background:#052e16!important;color:#34d399!important;}
.stTabs [data-baseweb="tab-list"]{background:#080e1e!important;border-color:#0e1a2f!important;}
section[data-testid="stSidebar"]{background:#070c18!important;border-right:1px solid #0e1a2f!important;}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load():
    cust = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Customers")
    txn  = pd.read_excel("FinTech_Dataset.xlsx", sheet_name="Transactions")
    cust["Registration_Date"] = pd.to_datetime(cust["Registration_Date"])
    return cust, txn

df_cust, df_txn = load()

with st.sidebar:
    st.markdown('<div class="sidebar-logo"><div class="sidebar-logo-text">👥 Customer</div><div class="sidebar-logo-sub">360° & Growth</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)
    years   = st.multiselect("Reg. Year",  sorted(df_cust["Year"].unique()),          default=sorted(df_cust["Year"].unique()))
    segs    = st.multiselect("Segment",    sorted(df_cust["Primary_Segment"].unique()),default=sorted(df_cust["Primary_Segment"].unique()))
    tiers   = st.multiselect("Tier",       ["Bronze","Silver","Gold","Platinum"],      default=["Bronze","Silver","Gold","Platinum"])
    regions = st.multiselect("Region",     sorted(df_cust["Region"].unique()),         default=sorted(df_cust["Region"].unique()))

df = df_cust[df_cust["Year"].isin(years)&df_cust["Primary_Segment"].isin(segs)&df_cust["Customer_Tier"].isin(tiers)&df_cust["Region"].isin(regions)].copy()
if df.empty: st.warning("No data."); st.stop()

total_cust   = len(df)
new_cust     = len(df[df["Year"]==df["Year"].max()])
churn_rate   = df["Is_Churned"].mean()*100
avg_nps      = df["NPS_Score"].mean()
avg_ltv      = df["LTV"].mean()
avg_cac      = df["CAC"].mean()
avg_ltv_cac  = df["LTV_CAC_Ratio"].mean()
high_churn   = (df["Churn_Risk"]=="High").sum()
avg_products = df["Products_Held"].mean()
kyc_ok       = (df["KYC_Status"]=="Verified").mean()*100

st.markdown("""<div class="page-hero">
<div class="page-hero-tag">FinSight · Customer Intelligence</div>
<div class="page-hero-title">Customer 360° & Growth</div>
<div class="page-hero-sub">Acquisition · NPS · Churn prediction · Cohort analysis · KYC health · Cross-sell opportunities</div>
</div>""", unsafe_allow_html=True)

c1,c2,c3,c4,c5,c6 = st.columns(6)
kpi(c1,"👥","Total Customers",    f"{total_cust:,}",    f"{new_cust} this year",      None, "#10b981")
kpi(c2,"📉","Churn Rate",         f"{churn_rate:.1f}%", f"{high_churn} high risk",    None, "#ef4444" if churn_rate>15 else "#10b981")
kpi(c3,"⭐","Net Promoter Score", f"{avg_nps:.0f}",     "customer sentiment",         None, "#6366f1" if avg_nps>30 else "#f59e0b")
kpi(c4,"💰","Avg Customer LTV",   fmt_inr(avg_ltv),     f"CAC: {fmt_inr(avg_cac)}",  None, "#f59e0b")
kpi(c5,"📊","LTV / CAC Ratio",    f"{avg_ltv_cac:.1f}x","healthy > 3x",              None, "#10b981" if avg_ltv_cac>3 else "#ef4444")
kpi(c6,"✅","KYC Completion",     f"{kyc_ok:.1f}%",     f"{avg_products:.1f} products/cust", None, "#14b8a6")
hr()

t1,t2,t3,t4 = st.tabs(["📈 Acquisition & Growth","💔 Churn & Retention","👤 Segmentation","🤖 AI Insights"])

# ═══ TAB 1 ═══════════════════════════════════════════════════
with t1:
    ca, cb = st.columns(2)
    with ca:
        section("Monthly Customer Acquisition", "#10b981")
        acq=df.groupby(["Year","Month_Number","Month"]).size().reset_index(name="New_Customers").sort_values(["Year","Month_Number"])
        acq["Period"]=acq["Month"].str[:3]+" "+acq["Year"].astype(str)
        fig=go.Figure()
        for i,yr in enumerate(sorted(acq["Year"].unique())):
            sub=acq[acq["Year"]==yr]
            fig.add_trace(go.Bar(x=sub["Period"],y=sub["New_Customers"],name=str(yr),marker_color=COLORS[i],opacity=0.85,marker_line_width=0))
        fig.update_layout(**BASE_LAYOUT,height=280,barmode="group",xaxis_tickangle=-30,xaxis_tickfont=dict(size=9))
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Acquisition Channel Mix", "#6366f1")
        ach=df["Channel_Acquired"].value_counts().reset_index(); ach.columns=["Channel","Count"]
        fig2=px.pie(ach,names="Channel",values="Count",hole=0.58,color_discrete_sequence=COLORS)
        fig2.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)),textfont=dict(size=11))
        fig2.update_layout(paper_bgcolor=CHART_BG,height=280,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("LTV by Customer Tier (Box Plot)", "#f59e0b")
        fig3=px.box(df,x="Customer_Tier",y="LTV",color="Customer_Tier",
            color_discrete_map={"Bronze":"#cd7f32","Silver":"#c0c0c0","Gold":"#ffd700","Platinum":"#e5e4e2"},
            category_orders={"Customer_Tier":["Bronze","Silver","Gold","Platinum"]})
        fig3.update_layout(**BASE_LAYOUT,height=270,showlegend=False)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("Products Held Distribution", "#8b5cf6")
        ph=df["Products_Held"].value_counts().reset_index(); ph.columns=["Products","Customers"]
        ph=ph.sort_values("Products")
        fig4=px.bar(ph,x="Products",y="Customers",color="Customers",
            color_continuous_scale=["#0e1a2f","#8b5cf6"],text="Customers")
        fig4.update_traces(textposition="outside",textfont=dict(size=11))
        fig4.update_layout(**BASE_LAYOUT,height=270,coloraxis_showscale=False)
        st.plotly_chart(fig4,use_container_width=True)

    section("Customer Acquisition by Region (Heatmap)", "#14b8a6")
    reg_mo=df.groupby(["Region","Quarter"]).size().reset_index(name="Count")
    pivot_rm=reg_mo.pivot(index="Region",columns="Quarter",values="Count").fillna(0)
    fig5=px.imshow(pivot_rm,color_continuous_scale=["#050911","#0e1a2f","#10b981"],aspect="auto",text_auto=True)
    fig5.update_layout(paper_bgcolor=CHART_BG,font=dict(family="Inter",color=TEXT_COL),height=260,margin=dict(l=5,r=5,t=5,b=5))
    st.plotly_chart(fig5,use_container_width=True)

# ═══ TAB 2 ═══════════════════════════════════════════════════
with t2:
    ca, cb = st.columns(2)
    with ca:
        section("Churn Risk Distribution", "#ef4444")
        cr=df["Churn_Risk"].value_counts().reset_index(); cr.columns=["Risk","Count"]
        rcm={"Low":"#10b981","Medium":"#f59e0b","High":"#ef4444"}
        fig=px.pie(cr,names="Risk",values="Count",hole=0.6,color="Risk",color_discrete_map=rcm)
        fig.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)),textfont=dict(size=12))
        fig.update_layout(paper_bgcolor=CHART_BG,height=270,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("Churn Probability by Segment & Tier", "#f59e0b")
        cp=df.groupby(["Primary_Segment","Customer_Tier"])["Churn_Probability"].mean().reset_index()
        pv=cp.pivot(index="Primary_Segment",columns="Customer_Tier",values="Churn_Probability").fillna(0)
        fig2=px.imshow(pv,color_continuous_scale=["#10b981","#f59e0b","#ef4444"],aspect="auto",
            zmin=0,zmax=1,text_auto=".2f")
        fig2.update_layout(paper_bgcolor=CHART_BG,font=dict(family="Inter",color=TEXT_COL),height=270,margin=dict(l=5,r=5,t=5,b=5))
        st.plotly_chart(fig2,use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        section("Last Active Days — At-Risk Customers", "#8b5cf6")
        fig3=px.histogram(df,x="Last_Active_Days",color="Churn_Risk",nbins=30,
            color_discrete_map={"Low":"#10b981","Medium":"#f59e0b","High":"#ef4444"},
            labels={"Last_Active_Days":"Days Since Last Active"})
        fig3.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig3,use_container_width=True)

    with cd:
        section("NPS Score Distribution", "#6366f1")
        fig4=px.histogram(df,x="NPS_Score",nbins=30,color_discrete_sequence=[COLORS[0]],
            labels={"NPS_Score":"NPS Score"})
        fig4.add_vline(x=0,line_dash="dot",line_color="#ef4444",annotation_text="Neutral",annotation_font_color="#ef4444")
        fig4.add_vline(x=df["NPS_Score"].mean(),line_dash="dot",line_color="#10b981",
            annotation_text=f"Avg {df['NPS_Score'].mean():.0f}",annotation_font_color="#10b981")
        fig4.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig4,use_container_width=True)

    section("NPS by Segment & Region", "#14b8a6")
    nps_seg=df.groupby("Primary_Segment")["NPS_Score"].mean().reset_index()
    nps_reg=df.groupby("Region")["NPS_Score"].mean().reset_index().sort_values("NPS_Score")
    ce, cf = st.columns(2)
    with ce:
        fig5=px.bar(nps_seg.sort_values("NPS_Score"),x="NPS_Score",y="Primary_Segment",orientation="h",
            color="NPS_Score",color_continuous_scale=["#ef4444","#f59e0b","#10b981"],
            text=nps_seg.sort_values("NPS_Score")["NPS_Score"].map(lambda x:f"{x:.0f}"))
        fig5.update_traces(textposition="outside",textfont=dict(size=11))
        fig5.update_layout(**BASE_LAYOUT,height=260,coloraxis_showscale=False)
        st.plotly_chart(fig5,use_container_width=True)
    with cf:
        fig6=px.bar(nps_reg,x="NPS_Score",y="Region",orientation="h",color="NPS_Score",
            color_continuous_scale=["#ef4444","#f59e0b","#10b981"],
            text=nps_reg["NPS_Score"].map(lambda x:f"{x:.0f}"))
        fig6.update_traces(textposition="outside",textfont=dict(size=11))
        fig6.update_layout(**BASE_LAYOUT,height=260,coloraxis_showscale=False)
        st.plotly_chart(fig6,use_container_width=True)

# ═══ TAB 3 ═══════════════════════════════════════════════════
with t3:
    ca, cb = st.columns(2)
    with ca:
        section("Age Band × Income Band Customer Matrix", "#6366f1")
        ai=df.groupby(["Age_Band","Income_Band"]).size().reset_index(name="Count")
        pv2=ai.pivot(index="Age_Band",columns="Income_Band",values="Count").fillna(0)
        fig=px.imshow(pv2,color_continuous_scale=["#050911","#6366f1","#10b981"],aspect="auto",text_auto=True)
        fig.update_layout(paper_bgcolor=CHART_BG,font=dict(family="Inter",color=TEXT_COL),height=280,margin=dict(l=5,r=5,t=5,b=5))
        st.plotly_chart(fig,use_container_width=True)

    with cb:
        section("KYC Status Breakdown", "#f59e0b")
        kyc=df["KYC_Status"].value_counts().reset_index(); kyc.columns=["Status","Count"]
        kycm={"Verified":"#10b981","Pending":"#f59e0b","Failed":"#ef4444","Expired":"#8b5cf6"}
        fig2=px.bar(kyc,x="Status",y="Count",color="Status",color_discrete_map=kycm,text="Count")
        fig2.update_traces(textposition="outside",textfont=dict(size=12))
        fig2.update_layout(**BASE_LAYOUT,height=280,showlegend=False)
        st.plotly_chart(fig2,use_container_width=True)

    section("Customer Value Segmentation (K-Means)", "#8b5cf6")
    Xc=df[["LTV","Products_Held","ARPU_Monthly","Last_Active_Days"]].copy()
    Xn=MinMaxScaler().fit_transform(Xc)
    km=KMeans(n_clusters=4,random_state=42,n_init=10).fit(Xn)
    df2=df.copy(); df2["Cluster"]="Segment "+pd.Series(km.labels_).astype(str).values
    cluster_means=df2.groupby("Cluster")[["LTV","Products_Held","ARPU_Monthly"]].mean()
    labels_map = {}
    for cl in cluster_means.index:
        ltv_v=cluster_means.loc[cl,"LTV"]
        if ltv_v==cluster_means["LTV"].max(): labels_map[cl]="💎 Premium"
        elif ltv_v==cluster_means["LTV"].min(): labels_map[cl]="🌱 Starter"
        elif cluster_means.loc[cl,"Products_Held"]==cluster_means["Products_Held"].max(): labels_map[cl]="🔗 Multi-Product"
        else: labels_map[cl]="📈 Growth"
    df2["Cluster_Name"]=df2["Cluster"].map(labels_map)

    cc2, cd2, ce2 = st.columns(3)
    with cc2:
        fig3=px.scatter(df2,x="LTV",y="ARPU_Monthly",color="Cluster_Name",size="Products_Held",
            color_discrete_sequence=COLORS,size_max=22,labels={"LTV":"Lifetime Value","ARPU_Monthly":"Monthly ARPU"})
        fig3.update_layout(**BASE_LAYOUT,height=270)
        st.plotly_chart(fig3,use_container_width=True)
    with cd2:
        cs=df2.groupby("Cluster_Name").agg(Count=("Customer_ID","count"),Avg_LTV=("LTV","mean"),
            Avg_Products=("Products_Held","mean"),Avg_ARPU=("ARPU_Monthly","mean"),
            Churn_Risk=("Churn_Probability","mean")).reset_index()
        st.dataframe(cs.style.format({"Avg_LTV":"₹{:,.0f}","Avg_ARPU":"₹{:,.0f}","Avg_Products":"{:.1f}","Churn_Risk":"{:.2f}"}),use_container_width=True,height=260)
    with ce2:
        fig4=px.pie(df2,names="Cluster_Name",values="LTV",hole=0.55,color_discrete_sequence=COLORS)
        fig4.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)))
        fig4.update_layout(paper_bgcolor=CHART_BG,height=270,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig4,use_container_width=True)

# ═══ TAB 4 — AI ═══════════════════════════════════════════════
with t4:
    st.markdown("""<div style="background:linear-gradient(135deg,#051a0f,#071a10);border:1px solid #0d3320;border-radius:16px;padding:20px 24px;margin-bottom:20px;">
    <div style="font-size:10px;letter-spacing:2px;color:#0d3320;text-transform:uppercase;margin-bottom:6px;">Machine Learning</div>
    <div style="font-size:18px;font-weight:700;color:#e8edf8;">Customer AI Intelligence</div>
    <div style="font-size:12px;color:#0a2a18;margin-top:4px;">Churn prediction model · Cross-sell scoring · LTV forecasting · Retention recommendations</div>
    </div>""", unsafe_allow_html=True)

    ca, cb = st.columns(2)
    with ca:
        section("⚠️ Churn Prediction Model (Logistic Regression)", "#ef4444")
        feat_df=df[["Age","Products_Held","LTV","CAC","NPS_Score","Last_Active_Days","Primary_Segment","Customer_Tier","Is_Churned"]].dropna().copy()
        for c2 in ["Primary_Segment","Customer_Tier"]: feat_df[c2]=LabelEncoder().fit_transform(feat_df[c2])
        X2=feat_df.drop("Is_Churned",axis=1); y2=feat_df["Is_Churned"].astype(int)
        lr=LogisticRegression(max_iter=500,random_state=42).fit(X2,y2)
        acc=lr.score(X2,y2)
        feat_imp=pd.DataFrame({"Feature":X2.columns,"Coefficient":np.abs(lr.coef_[0])}).sort_values("Coefficient")
        fig=px.bar(feat_imp,x="Coefficient",y="Feature",orientation="h",color="Coefficient",
            color_continuous_scale=["#0e1a2f","#ef4444"],
            text=feat_imp["Coefficient"].map(lambda x:f"{x:.3f}"))
        fig.update_traces(textposition="outside",textfont=dict(size=10))
        fig.update_layout(**BASE_LAYOUT,height=280,coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
        high_r=df[df["Churn_Risk"]=="High"]
        st.markdown(f"""<div class="insight-box"><div class="insight-title">🤖 CHURN MODEL RESULTS</div>
            <div class="insight-row"><span class="insight-key">Model</span><span class="insight-val purple">Logistic Regression</span></div>
            <div class="insight-row"><span class="insight-key">Training Accuracy</span><span class="insight-val {'green' if acc>0.7 else 'orange'}">{acc:.1%}</span></div>
            <div class="insight-row"><span class="insight-key">High Risk Customers</span><span class="insight-val red">{len(high_r):,}</span></div>
            <div class="insight-row"><span class="insight-key">Revenue at Risk (LTV)</span><span class="insight-val red">{fmt_inr(high_r['LTV'].sum())}</span></div>
            <div class="insight-row"><span class="insight-key">Top Churn Driver</span><span class="insight-val orange">{feat_imp.iloc[-1]['Feature']}</span></div>
        </div>""", unsafe_allow_html=True)

    with cb:
        section("🎯 Cross-Sell Opportunity Score", "#10b981")
        df3=df.copy()
        df3["CrossSell_Score"]=(
            (df3["Products_Held"].max()-df3["Products_Held"])/df3["Products_Held"].max()*40 +
            df3["LTV"]/df3["LTV"].max()*35 +
            (1-df3["Churn_Probability"])*25
        ).round(1)
        df3["Opportunity"]=pd.cut(df3["CrossSell_Score"],bins=[0,30,60,100],labels=["Low","Medium","High"])
        op=df3["Opportunity"].value_counts().reset_index(); op.columns=["Opportunity","Count"]
        opc={"Low":"#6b7280","Medium":"#f59e0b","High":"#10b981"}
        fig2=px.pie(op,names="Opportunity",values="Count",hole=0.58,color="Opportunity",color_discrete_map=opc)
        fig2.update_traces(textinfo="percent+label",marker=dict(line=dict(color="#050911",width=2)),textfont=dict(size=12))
        fig2.update_layout(paper_bgcolor=CHART_BG,height=220,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),font=dict(family="Inter",color=TEXT_COL))
        st.plotly_chart(fig2,use_container_width=True)
        high_op=df3[df3["Opportunity"]=="High"]
        st.markdown(f"""<div class="insight-box"><div class="insight-title">🎯 CROSS-SELL INSIGHTS</div>
            <div class="insight-row"><span class="insight-key">High Opportunity Customers</span><span class="insight-val green">{len(high_op):,}</span></div>
            <div class="insight-row"><span class="insight-key">Avg Products Held</span><span class="insight-val">{high_op['Products_Held'].mean():.1f} / 6</span></div>
            <div class="insight-row"><span class="insight-key">Potential LTV Uplift</span><span class="insight-val green">{fmt_inr(high_op['LTV'].sum()*0.15)} (est.)</span></div>
            <div class="insight-row"><span class="insight-key">Top Target Segment</span><span class="insight-val purple">{high_op['Primary_Segment'].mode()[0]}</span></div>
        </div>""", unsafe_allow_html=True)

    hr()
    section("🎯 AI-Generated Customer Recommendations", "#f59e0b")
    c1r,c2r,c3r = st.columns(3)
    top_churn_seg=df.groupby("Primary_Segment")["Churn_Probability"].mean().idxmax()
    kyc_fail_count=(df["KYC_Status"].isin(["Failed","Expired"])).sum()
    nps_low_seg=df.groupby("Primary_Segment")["NPS_Score"].mean().idxmin()
    with c1r: rec_card("🚨 RETENTION","urgent",f"Urgent: Re-engage {top_churn_seg} Customers",f"{top_churn_seg} has the highest average churn probability. Launch a targeted retention programme — personalised offers, dedicated relationship managers, and proactive outreach for customers inactive 60+ days.")
    with c2r: rec_card("📋 COMPLIANCE","warning",f"Resolve {kyc_fail_count} KYC Issues",f"{kyc_fail_count} customers have Failed or Expired KYC status. This blocks product upgrades and increases regulatory risk. Initiate automated re-KYC workflows with WhatsApp/email nudges to resolve within 30 days.")
    with c3r: rec_card("⭐ NPS","info",f"Improve Experience in {nps_low_seg}",f"{nps_low_seg} has the lowest NPS score. Conduct voice-of-customer interviews, review support ticket themes, and implement a closed-loop feedback programme to systematically address pain points.")

st.markdown('<div style="text-align:center;padding:24px 0 8px;color:#0e1a2f;font-size:11px;border-top:1px solid #0a1020;margin-top:24px;">FinSight Analytics Suite · Customer 360° · Streamlit + Plotly + scikit-learn</div>', unsafe_allow_html=True)
