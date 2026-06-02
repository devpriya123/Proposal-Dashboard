import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from groq import Groq
import os
from dotenv import load_dotenv
from db_config import get_sql_connection_from_config, get_snowflake_connection_from_config

# Load environment variables from .env file
load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BUPRG Proposal Dashboard – Tata Steel",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Header bar */
    .header-bar {
        background: linear-gradient(90deg, #003087 0%, #0057b8 100%);
        color: white;
        padding: 14px 24px;
        border-radius: 8px;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .header-bar h1 { margin: 0; font-size: 1.4rem; font-weight: 700; color: white; }
    .header-bar p  { margin: 0; font-size: 0.8rem; opacity: 0.85; }

    /* KPI cards */
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 14px 18px;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    }
    .kpi-card .kpi-value { font-size: 1.8rem; font-weight: 700; color: #003087; }
    .kpi-card .kpi-label { font-size: 0.75rem; color: #666; margin-top: 2px; }
    .kpi-card .kpi-sub   { font-size: 0.7rem; color: #999; margin-top: 2px; }

    /* Status badges */
    .badge-recommended { background:#d4edda; color:#155724; padding:2px 8px; border-radius:12px; font-size:0.72rem; }
    .badge-awaited     { background:#fff3cd; color:#856404; padding:2px 8px; border-radius:12px; font-size:0.72rem; }
    .badge-approved    { background:#cce5ff; color:#004085; padding:2px 8px; border-radius:12px; font-size:0.72rem; }
    .badge-atr         { background:#f8d7da; color:#721c24; padding:2px 8px; border-radius:12px; font-size:0.72rem; }

    /* Section headers */
    .section-title {
        background: #003087;
        color: white;
        padding: 7px 14px;
        border-radius: 6px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }

    /* Sidebar */
    .css-1d391kg { background: #f8f9fa; }

    /* Chat messages */
    .chat-user { background:#003087; color:white; padding:10px 14px; border-radius:14px 14px 4px 14px; margin:6px 0; font-size:0.88rem; }
    .chat-ai   { background:#f0f4ff; color:#1a1a2e; padding:10px 14px; border-radius:14px 14px 14px 4px; margin:6px 0; font-size:0.88rem; }

    div[data-testid="stMetric"] { background:#f8f9fb; border-radius:10px; padding:12px; border:1px solid #e8eaf0; }
    div[data-testid="stMetric"] label { font-size:0.75rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Data loader ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_data():
    """Load data from Snowflake > SQL Server > Excel"""
    
    # Try Snowflake first
    try:
        snowflake_conn = get_snowflake_connection_from_config()
        if snowflake_conn is not None:
            st.info("❄️ Loading data from Snowflake...", icon="ℹ️")
            df = snowflake_conn.load_proposals_data()
            if not df.empty:
                st.success("✅ Data loaded from Snowflake", icon="✅")
                return df
    except Exception as e:
        st.warning(f"Snowflake error: {str(e)}")
    
    # Try SQL Server next
    try:
        sql_conn = get_sql_connection_from_config()
        if sql_conn is not None:
            st.info("📊 Loading data from SQL Server...", icon="ℹ️")
            df = sql_conn.load_proposals_data()
            
            if not df.empty:
                st.success("✅ Data loaded from SQL Server", icon="✅")
                return df
            else:
                st.warning("⚠️ Could not load from SQL Server, using Excel fallback...", icon="⚠️")
    except Exception as e:
        # If any error occurs with SQL (including secrets not found), skip to Excel
        pass
    
    # Fallback: Load from Excel
    try:
        st.info("📄 Loading data from Excel file...", icon="ℹ️")
        df = pd.read_excel("2303_CEP_FY27-Mastersheet.xlsx", sheet_name="Master Sheet", header=1)
        df = df.dropna(subset=["Status"])
        num_cols = {"Capex \n(Rs. Cr)": "Capex", "FY-27 ": "FY27", "FY-28": "FY28", "FY-29": "FY29", "FY-30 Beyond": "FY30"}
        df = df.rename(columns=num_cols)
        for c in ["Capex", "FY27", "FY28", "FY29", "FY30"]:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df["Category_clean"] = df["Category"].str.replace(r"^\d+\.\s*", "", regex=True)
        df["BUPRG_clean"] = df["BUPRG"].str.replace(r"^\d+\.\s*", "", regex=True)
        st.success("✅ Data loaded from Excel (970 proposals)", icon="✅")
        return df
    except FileNotFoundError as e:
        st.error(f"❌ Excel file not found: {str(e)}")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"❌ Error loading Excel: {str(e)}")
        return pd.DataFrame()

df = load_data()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Tata_Steel_Logo.svg/320px-Tata_Steel_Logo.svg.png", width=150)
    st.markdown("### 🔎 Filters")

    budget_year = st.multiselect("Budget Year (CEP)", options=sorted(df["CEP"].dropna().unique()), default=sorted(df["CEP"].dropna().unique()))
    buprg_sel   = st.multiselect("BUPRG", options=sorted(df["BUPRG_clean"].dropna().unique()), default=sorted(df["BUPRG_clean"].dropna().unique()))
    status_sel  = st.multiselect("Status", options=sorted(df["Status"].dropna().unique()), default=sorted(df["Status"].dropna().unique()))
    priority_sel = st.multiselect("Priority", options=sorted(df["Priority 1"].dropna().unique()), default=sorted(df["Priority 1"].dropna().unique()))
    loc_opts    = sorted(df["Business Location"].dropna().unique())
    loc_sel     = st.multiselect("Business Location", options=loc_opts, default=loc_opts)
    cat_opts    = sorted(df["Category_clean"].dropna().unique())
    cat_sel     = st.multiselect("Category", options=cat_opts, default=cat_opts)

    st.markdown("---")
    st.markdown("### 🤖 Groq AI Key")
    # Load Groq API key from environment variable or sidebar input
    groq_key = os.getenv("GROQ_API_KEY", "")
    if not groq_key:
        groq_key = st.text_input("Enter your Groq API key", type="password", placeholder="gsk_...")
    else:
        st.success("✅ AI Agent Active (API key loaded from environment)")
    st.caption("Get free key → [console.groq.com](https://console.groq.com)")

# ── Filter dataframe ──────────────────────────────────────────────────────────
mask = (
    df["CEP"].isin(budget_year) &
    df["BUPRG_clean"].isin(buprg_sel) &
    df["Status"].isin(status_sel) &
    df["Priority 1"].isin(priority_sel) &
    df["Business Location"].isin(loc_sel) &
    df["Category_clean"].isin(cat_sel)
)
fdf = df[mask]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-bar">
  <div>
    <h1>🏭 BUPRG Proposal Dashboard</h1>
    <p>Tata Steel | Capital Expenditure Planning | FY27 Mastersheet</p>
  </div>
  <div style="text-align:right">
    <p style="font-size:0.9rem;font-weight:600;">Data Date: FY 2026–27</p>
    <p>BUPRG Capital Review</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Executive Summary", "📍 Location Analysis", "📁 Category Breakdown", "🗂️ Proposal Explorer", "🤖 AI Analyst"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 – EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    total_proposals = len(fdf)
    total_capex     = fdf["Capex"].sum()
    recommended     = len(fdf[fdf["Status"] == "BUPRG Recommended"])
    awaited         = len(fdf[fdf["Status"] == "BUPRG Awaited"])
    approved        = len(fdf[fdf["Status"] == "Approved"])
    atr             = len(fdf[fdf["Status"] == "BUPRG ATR"])
    high_priority   = len(fdf[fdf["Priority 1"] == "High"])

    # KPI row
    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
    metrics = [
        (c1, "Total Proposals",   f"{total_proposals:,}",    None),
        (c2, "Total Capex (Cr)",  f"₹{total_capex:,.0f}",    None),
        (c3, "Recommended",       f"{recommended:,}",         f"{recommended/total_proposals*100:.1f}%"),
        (c4, "BUPRG Awaited",     f"{awaited:,}",             f"{awaited/total_proposals*100:.1f}%"),
        (c5, "Approved",          f"{approved:,}",            None),
        (c6, "ATR",               f"{atr:,}",                 None),
        (c7, "High Priority",     f"{high_priority:,}",       f"{high_priority/total_proposals*100:.1f}%"),
    ]
    for col, label, val, delta in metrics:
        col.metric(label, val, delta)

    st.markdown("---")
    col_l, col_r = st.columns([1, 1])

    # Status donut
    with col_l:
        st.markdown('<div class="section-title">📌 Proposal Status Distribution</div>', unsafe_allow_html=True)
        status_grp = fdf.groupby("Status").agg(Count=("Capex","count"), Capex=("Capex","sum")).reset_index()
        fig = px.pie(status_grp, names="Status", values="Count",
                     hole=0.52,
                     color="Status",
                     color_discrete_map={
                         "BUPRG Recommended": "#28a745",
                         "BUPRG Awaited":     "#ffc107",
                         "Approved":          "#007bff",
                         "BUPRG ATR":         "#dc3545",
                         "Form":              "#6c757d",
                         "Dropped":           "#adb5bd",
                     })
        fig.update_traces(textposition="outside", textinfo="percent+label")
        fig.update_layout(showlegend=False, margin=dict(t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True)

    # Capex by status bar
    with col_r:
        st.markdown('<div class="section-title">💰 Capex by Status (Rs. Cr)</div>', unsafe_allow_html=True)
        fig2 = px.bar(status_grp.sort_values("Capex", ascending=True),
                      x="Capex", y="Status", orientation="h",
                      color="Status", text=status_grp.sort_values("Capex")["Capex"].apply(lambda x: f"₹{x:,.0f}"),
                      color_discrete_map={
                          "BUPRG Recommended": "#28a745",
                          "BUPRG Awaited":     "#ffc107",
                          "Approved":          "#007bff",
                          "BUPRG ATR":         "#dc3545",
                          "Form":              "#6c757d",
                      })
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=False, margin=dict(t=10, b=10), height=300, xaxis_title="Capex (Rs. Cr)", yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    col_a, col_b = st.columns([1, 1])

    # FY-wise phasing
    with col_a:
        st.markdown('<div class="section-title">📅 Capex Phasing – FY27 to FY30+</div>', unsafe_allow_html=True)
        fy_data = pd.DataFrame({
            "FY": ["FY 2026-27", "FY 2027-28", "FY 2028-29", "FY 2029-30+"],
            "Capex": [fdf["FY27"].sum(), fdf["FY28"].sum(), fdf["FY29"].sum(), fdf["FY30"].sum()]
        })
        colors = ["#003087", "#0057b8", "#4a90d9", "#a8c8f0"]
        fig3 = px.bar(fy_data, x="FY", y="Capex", color="FY",
                      color_discrete_sequence=colors,
                      text=fy_data["Capex"].apply(lambda x: f"₹{x:,.0f}"))
        fig3.update_traces(textposition="outside")
        fig3.update_layout(showlegend=False, margin=dict(t=10, b=10), height=300, yaxis_title="Rs. Cr", xaxis_title="")
        st.plotly_chart(fig3, use_container_width=True)

    # BUPRG unit capex
    with col_b:
        st.markdown('<div class="section-title">🏢 Capex by BUPRG Unit (Rs. Cr)</div>', unsafe_allow_html=True)
        buprg_grp = fdf.groupby("BUPRG_clean")["Capex"].sum().reset_index().sort_values("Capex", ascending=True)
        fig4 = px.bar(buprg_grp, x="Capex", y="BUPRG_clean", orientation="h",
                      color="Capex", color_continuous_scale=["#a8c8f0","#003087"],
                      text=buprg_grp["Capex"].apply(lambda x: f"₹{x:,.0f}"))
        fig4.update_traces(textposition="outside")
        fig4.update_layout(showlegend=False, coloraxis_showscale=False, margin=dict(t=10, b=10), height=300, xaxis_title="Rs. Cr", yaxis_title="")
        st.plotly_chart(fig4, use_container_width=True)

    # Priority treemap
    st.markdown('<div class="section-title">🗺️ Capex Treemap – Category × Priority</div>', unsafe_allow_html=True)
    tree_df = fdf.dropna(subset=["Capex"]).copy()
    tree_df = tree_df[tree_df["Capex"] > 0]
    fig5 = px.treemap(tree_df, path=["Category_clean", "Priority 1"], values="Capex",
                      color="Capex", color_continuous_scale=px.colors.sequential.Blues,
                      hover_data={"Capex": ":,.1f"})
    fig5.update_layout(margin=dict(t=10, b=10), height=350)
    st.plotly_chart(fig5, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 – LOCATION ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">📍 Proposals & Capex by Business Location</div>', unsafe_allow_html=True)
    loc_grp = fdf.groupby("Business Location").agg(
        Count=("Capex","count"), Capex=("Capex","sum"),
        FY27=("FY27","sum"), FY28=("FY28","sum"), FY29=("FY29","sum")
    ).reset_index().sort_values("Capex", ascending=False)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(loc_grp.head(12), x="Business Location", y="Capex",
                     color="Count", color_continuous_scale=px.colors.sequential.Blues,
                     text=loc_grp.head(12)["Capex"].apply(lambda x: f"₹{x:,.0f}"),
                     title="Total Capex by Location")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=380, margin=dict(t=40, b=10), xaxis_tickangle=-30, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(loc_grp.head(12), x="Business Location", y="Count",
                      color="Count", color_continuous_scale=px.colors.sequential.Oranges,
                      text="Count", title="Number of Proposals by Location")
        fig2.update_traces(textposition="outside")
        fig2.update_layout(height=380, margin=dict(t=40, b=10), xaxis_tickangle=-30, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">📅 FY-wise Phasing by Location (Top 10)</div>', unsafe_allow_html=True)
    top_loc = loc_grp.head(10)["Business Location"].tolist()
    fy_loc = fdf[fdf["Business Location"].isin(top_loc)].groupby("Business Location")[["FY27","FY28","FY29","FY30"]].sum().reset_index()
    fy_melt = fy_loc.melt(id_vars="Business Location", value_vars=["FY27","FY28","FY29","FY30"], var_name="FY", value_name="Capex")
    fig3 = px.bar(fy_melt, x="Business Location", y="Capex", color="FY",
                  barmode="group", color_discrete_sequence=["#003087","#0057b8","#4a90d9","#a8c8f0"])
    fig3.update_layout(height=380, margin=dict(t=10, b=10), xaxis_tickangle=-30)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">📋 Location Summary Table</div>', unsafe_allow_html=True)
    loc_grp["Capex"] = loc_grp["Capex"].round(2)
    loc_grp["FY27"]  = loc_grp["FY27"].round(2)
    loc_grp["FY28"]  = loc_grp["FY28"].round(2)
    loc_grp["FY29"]  = loc_grp["FY29"].round(2)
    st.dataframe(loc_grp.rename(columns={"Business Location":"Location","Count":"# Proposals","Capex":"Total Capex (Cr)","FY27":"FY27 (Cr)","FY28":"FY28 (Cr)","FY29":"FY29 (Cr)"}),
                 use_container_width=True, height=320)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 – CATEGORY BREAKDOWN
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">📁 Investment Category Analysis</div>', unsafe_allow_html=True)
    cat_grp = fdf.groupby("Category_clean").agg(Count=("Capex","count"), Capex=("Capex","sum")).reset_index().sort_values("Capex", ascending=False)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.pie(cat_grp, names="Category_clean", values="Capex", title="Capex Share by Category",
                     color_discrete_sequence=px.colors.sequential.Blues_r)
        fig.update_traces(textposition="auto", textinfo="percent+label")
        fig.update_layout(height=360, showlegend=False, margin=dict(t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(cat_grp, x="Category_clean", y="Count", title="Proposal Count by Category",
                      color="Count", color_continuous_scale=px.colors.sequential.Oranges, text="Count")
        fig2.update_traces(textposition="outside")
        fig2.update_layout(height=360, showlegend=False, coloraxis_showscale=False, margin=dict(t=40,b=10), xaxis_tickangle=-30)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">🔀 Category × Status Heatmap</div>', unsafe_allow_html=True)
    heat = fdf.groupby(["Category_clean","Status"])["Capex"].sum().reset_index()
    heat_pivot = heat.pivot(index="Category_clean", columns="Status", values="Capex").fillna(0)
    fig3 = px.imshow(heat_pivot, color_continuous_scale="Blues", aspect="auto",
                     labels=dict(x="Status", y="Category", color="Capex (Rs Cr)"),
                     text_auto=".0f")
    fig3.update_layout(height=380, margin=dict(t=10,b=10))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">🏗️ Execution Agency Breakdown</div>', unsafe_allow_html=True)
    agency = fdf.groupby("Execution Agency").agg(Count=("Capex","count"), Capex=("Capex","sum")).reset_index().sort_values("Capex",ascending=False)
    fig4 = px.bar(agency.head(8), x="Execution Agency", y="Capex",
                  color="Count", color_continuous_scale="Blues", text=agency.head(8)["Capex"].apply(lambda x: f"₹{x:,.0f}"))
    fig4.update_traces(textposition="outside")
    fig4.update_layout(height=320, coloraxis_showscale=False, margin=dict(t=10,b=10))
    st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 – PROPOSAL EXPLORER
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">🗂️ Proposal Explorer – Search & Filter</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search = st.text_input("🔍 Search proposal descriptions", placeholder="e.g. crane, safety, EAF...")
    with col2:
        capex_min, capex_max = float(fdf["Capex"].min()), float(fdf["Capex"].max())
        capex_range = st.slider("Capex Range (Rs. Cr)", capex_min, capex_max, (capex_min, capex_max))
    with col3:
        sort_col = st.selectbox("Sort by", ["Capex", "FY27", "FY28", "Status"])

    explore_df = fdf.copy()
    if search:
        explore_df = explore_df[explore_df["Proposal Description"].str.contains(search, case=False, na=False)]
    explore_df = explore_df[(explore_df["Capex"] >= capex_range[0]) & (explore_df["Capex"] <= capex_range[1])]
    explore_df = explore_df.sort_values(sort_col, ascending=False)

    st.caption(f"Showing {len(explore_df):,} proposals")

    display_cols = ["BUPRG_clean","Proposal Description","Category_clean","Business Location","Status","Priority 1","Capex","FY27","FY28","FY29"]
    renamed = {"BUPRG_clean":"BUPRG","Category_clean":"Category","Priority 1":"Priority"}
    show_df = explore_df[display_cols].rename(columns=renamed)

    def highlight_status(val):
        colors = {
            "BUPRG Recommended": "background-color:#d4edda; color:#155724",
            "BUPRG Awaited":     "background-color:#fff3cd; color:#856404",
            "Approved":          "background-color:#cce5ff; color:#004085",
            "BUPRG ATR":         "background-color:#f8d7da; color:#721c24",
        }
        return colors.get(val, "")

    st.dataframe(
        show_df.style.map(highlight_status, subset=["Status"]),
        use_container_width=True, height=480
    )

    csv_data = show_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv_data, "buprg_filtered.csv", "text/csv")


# ═══════════════════════════════════════════════════════════════════════════════
# AI ANALYST – REAL-TIME DATA ACCESS
# ═══════════════════════════════════════════════════════════════════════════════
def generate_dynamic_context(df_current, df_full):
    """Generate real-time context from current filtered data"""
    
    # Safety proposals above ₹10 Cr
    safety_high = df_current[
        (df_current['Category_clean'] == 'Safety') & 
        (df_current['Capex'] >= 10)
    ].sort_values('Capex', ascending=False)
    
    # High priority proposals
    high_priority = df_current[df_current['Priority 1'] == 'High'].sort_values('Capex', ascending=False)
    
    # Awaited proposals
    awaited = df_current[df_current['Status'] == 'BUPRG Awaited'].sort_values('Capex', ascending=False)
    
    # Build comprehensive context
    context = f"""
You are an expert capital expenditure analyst for Tata Steel with real-time access to the BUPRG FY27 Mastersheet.

═══════════════════════════════════════════════════════════════════════════════
REAL-TIME DATASET SUMMARY (Current Filters Applied)
═══════════════════════════════════════════════════════════════════════════════
📊 OVERVIEW:
- Total Proposals: {len(df_current):,}
- Total Capex: ₹{df_current['Capex'].sum():,.1f} Cr
- Data Last Updated: Real-time

📌 STATUS BREAKDOWN:
- BUPRG Awaited: {len(df_current[df_current['Status']=='BUPRG Awaited']):,} proposals (₹{df_current[df_current['Status']=='BUPRG Awaited']['Capex'].sum():,.1f} Cr)
- BUPRG Recommended: {len(df_current[df_current['Status']=='BUPRG Recommended']):,} proposals (₹{df_current[df_current['Status']=='BUPRG Recommended']['Capex'].sum():,.1f} Cr)
- Approved: {len(df_current[df_current['Status']=='Approved']):,} proposals (₹{df_current[df_current['Status']=='Approved']['Capex'].sum():,.1f} Cr)
- BUPRG ATR: {len(df_current[df_current['Status']=='BUPRG ATR']):,} proposals (₹{df_current[df_current['Status']=='BUPRG ATR']['Capex'].sum():,.1f} Cr)

🎯 PRIORITY ANALYSIS:
- High Priority: {len(df_current[df_current['Priority 1']=='High']):,} proposals (₹{df_current[df_current['Priority 1']=='High']['Capex'].sum():,.1f} Cr)
- Medium Priority: {len(df_current[df_current['Priority 1']=='Medium']):,} proposals
- Low Priority: {len(df_current[df_current['Priority 1']=='Low']):,} proposals

📅 FY-WISE CAPEX PHASING:
- FY27: ₹{df_current['FY27'].sum():,.1f} Cr
- FY28: ₹{df_current['FY28'].sum():,.1f} Cr
- FY29: ₹{df_current['FY29'].sum():,.1f} Cr
- FY30+: ₹{df_current['FY30'].sum():,.1f} Cr

📂 TOP CATEGORIES BY CAPEX:
{df_current.groupby('Category_clean')['Capex'].sum().sort_values(ascending=False).head(10).to_string()}

🏢 TOP BUPRG UNITS BY CAPEX:
{df_current.groupby('BUPRG_clean')['Capex'].sum().sort_values(ascending=False).to_string()}

📍 TOP LOCATIONS BY CAPEX:
{df_current.groupby('Business Location')['Capex'].sum().sort_values(ascending=False).head(8).to_string()}

═══════════════════════════════════════════════════════════════════════════════
DETAILED DATA ACCESS – Query-Specific Information
═══════════════════════════════════════════════════════════════════════════════
"""
    
    # Safety proposals above ₹10 Cr (detailed)
    if len(safety_high) > 0:
        context += f"\n🛡️ SAFETY PROPOSALS ABOVE ₹10 CR ({len(safety_high)} proposals):\n"
        for idx, row in safety_high.head(15).iterrows():
            context += f"  • {row['Proposal Description'][:60]} - ₹{row['Capex']:,.0f} Cr - Status: {row['Status']}\n"
    else:
        context += "\n🛡️ SAFETY PROPOSALS ABOVE ₹10 CR: None found in current filters\n"
    
    # Top awaited proposals
    if len(awaited) > 0:
        context += f"\n⏳ TOP {min(10, len(awaited))} AWAITED PROPOSALS (by Capex):\n"
        for idx, row in awaited.head(10).iterrows():
            context += f"  • {row['Proposal Description'][:60]} - ₹{row['Capex']:,.0f} Cr - BUPRG: {row['BUPRG_clean']}\n"
    
    # High priority proposals
    if len(high_priority) > 0:
        context += f"\n🔴 HIGH PRIORITY PROPOSALS ({len(high_priority)} proposals):\n"
        for idx, row in high_priority.head(10).iterrows():
            context += f"  • {row['Proposal Description'][:60]} - ₹{row['Capex']:,.0f} Cr - Status: {row['Status']}\n"
    
    context += f"\n═══════════════════════════════════════════════════════════════════════════════\n"
    context += "You have full access to the BUPRG FY27 Mastersheet. Provide detailed, data-driven insights.\n"
    context += "When asked for specific proposals (e.g., safety, high priority), reference the actual data above.\n"
    
    return context


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 – AI ANALYST (GROQ)
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">🤖 AI Analyst – Ask anything about the data (Powered by Groq)</div>', unsafe_allow_html=True)

    if not groq_key:
        st.info("👈 Enter your Groq API key in the sidebar to activate AI Analyst.\n\nGet a free key at [console.groq.com](https://console.groq.com)", icon="🔑")
    else:
        # Generate real-time context with current filtered data
        context_summary = generate_dynamic_context(fdf, df)

        # Chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Suggested questions
        st.markdown("**💡 Suggested questions:**")
        q_cols = st.columns(3)
        suggestions = [
            "Which BUPRG unit has the highest pending capex?",
            "Summarize top 5 Growth category proposals",
            "What is the FY28 capex risk if awaited proposals are delayed?",
            "Which location needs the most attention?",
            "List safety proposals above ₹10 Cr",
            "What % of capex is still awaiting BUPRG approval?",
        ]
        for i, q in enumerate(suggestions):
            if q_cols[i % 3].button(q, key=f"sq_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                st.rerun()

        st.markdown("---")

        # Render chat
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f'<div class="chat-user">👤 {msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-ai">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

        # Input
        user_input = st.chat_input("Ask anything about proposals, capex, locations...")

        if user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})

        # Process if last message is from user
        if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
            try:
                client = Groq(api_key=groq_key)
                messages = [{"role": "system", "content": context_summary}]
                for m in st.session_state.chat_history[-8:]:
                    messages.append(m)

                with st.spinner("Analyzing with Groq LLaMA 3.3..."):
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=messages,
                        max_tokens=1000,
                        temperature=0.3,
                    )
                    answer = response.choices[0].message.content
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                st.rerun()

            except Exception as e:
                st.error(f"Groq API error: {str(e)}")

        if st.session_state.chat_history:
            if st.button("🗑️ Clear chat"):
                st.session_state.chat_history = []
                st.rerun()

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("<p style='text-align:center; font-size:0.75rem; color:#aaa;'>BUPRG Proposal Dashboard · Tata Steel · FY27 · Built with Streamlit + Groq AI</p>", unsafe_allow_html=True)
