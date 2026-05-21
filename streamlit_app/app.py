import os
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv
from cryptography.hazmat.primitives import serialization
from snowflake.snowpark import Session

import base64

load_dotenv(Path(__file__).resolve().parent.parent / "configs" / ".env", override=True)


def _get_config(key, default=""):
    """Read from st.secrets (Streamlit Cloud) first, then fall back to env vars."""
    try:
        return st.secrets[key]
    except (KeyError, FileNotFoundError):
        return os.getenv(key, default)

# -- Color palette --
COLORS = {
    "primary": "#0EA5E9",
    "secondary": "#06B6D4",
    "accent": "#8B5CF6",
    "success": "#10B981",
    "warning": "#F59E0B",
    "text": "#F1F5F9",
    "bg_card": "#1E293B",
    "bg_dark": "#0F172A",
}
PALETTE = [COLORS["primary"], COLORS["secondary"], COLORS["accent"],
           COLORS["success"], COLORS["warning"], "#EF4444"]

st.set_page_config(page_title="NYC Taxi Executive Dashboard", layout="wide")

# -- Custom CSS --
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1E293B 0%, #334155 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.3);
    }
    div[data-testid="stMetric"] label {
        color: #94A3B8 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #F1F5F9 !important;
        font-size: 1.8rem !important;
        font-weight: 700;
    }
    .page-header {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 0.2rem;
    }
    .page-subheader {
        font-size: 0.95rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    section[data-testid="stSidebar"] {
        background: #0F172A;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #CBD5E1 !important;
    }
</style>
""", unsafe_allow_html=True)

GRID = "#1E293B"


def base_layout(**overrides):
    """Return a Plotly layout dict with project defaults, merged with overrides."""
    defaults = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#CBD5E1", size=12),
        margin=dict(l=40, r=20, t=40, b=40),
        xaxis=dict(gridcolor=GRID, showgrid=True),
        yaxis=dict(gridcolor=GRID, showgrid=True),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    defaults.update(overrides)
    return defaults


# -- Snowflake connection (key-pair auth) --
@st.cache_resource
def get_session():
    # Load private key: from file (local) or inline PEM string (Streamlit Cloud)
    key_path = _get_config("PRIVATE_KEY_PATH")
    private_key_pem = _get_config("PRIVATE_KEY_PEM")

    if private_key_pem:
        # Streamlit Cloud: PEM content stored as a secret string
        pem_bytes = private_key_pem.encode("utf-8")
    elif key_path:
        # Local: read PEM from file
        with open(key_path, "rb") as f:
            pem_bytes = f.read()
    else:
        raise ValueError("Set PRIVATE_KEY_PATH or PRIVATE_KEY_PEM in .env or st.secrets")

    p_key = serialization.load_pem_private_key(pem_bytes, password=None)
    pkb = p_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return Session.builder.configs({
        "account":      _get_config("SF_URL").replace(".snowflakecomputing.com", ""),
        "user":         _get_config("SF_USER"),
        "private_key":  pkb,
        "database":     _get_config("SF_DATABASE", "TAXI_DEMO_DB"),
        "schema":       _get_config("SF_SCHEMA", "ANALYTICS"),
        "warehouse":    _get_config("SF_WAREHOUSE", "PRODUCT_WH"),
        "role":         _get_config("SF_ROLE", "ACCOUNTADMIN"),
    }).create()


session = get_session()


@st.cache_data(ttl=300)
def run_query(sql: str) -> pd.DataFrame:
    return session.sql(sql).to_pandas()


# -- Sidebar --
st.sidebar.markdown("### NYC Taxi Analytics")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigate", [
    "Executive Overview",
    "Hourly Summary",
    "Payment Summary",
    "Taxi Zone Lookup",
], label_visibility="collapsed")
st.sidebar.markdown("---")
st.sidebar.caption("Data: Jan 2026 | TAXI_DEMO_DB")


# =====================================================================
# Page 1: Executive Overview
# =====================================================================
if page == "Executive Overview":
    st.markdown('<div class="page-header">Executive Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subheader">NYC Taxi Trip Analytics  |  January 2026</div>',
                unsafe_allow_html=True)

    daily = run_query("SELECT * FROM ANALYTICS.V_DAILY_TRIP_SUMMARY ORDER BY PICKUP_DATE")
    payments = run_query("SELECT * FROM ANALYTICS.V_PAYMENT_BREAKDOWN")
    hourly_agg = run_query("""
        SELECT PICKUP_HOUR, SUM(TRIP_COUNT) AS TOTAL_TRIPS,
               ROUND(SUM(TOTAL_REVENUE), 2) AS TOTAL_REVENUE
        FROM ANALYTICS.TAXI_HOURLY_SUMMARY
        GROUP BY PICKUP_HOUR ORDER BY PICKUP_HOUR
    """)
    boroughs = run_query("SELECT * FROM ANALYTICS.V_BOROUGH_ZONE_COUNTS")

    # KPIs
    total_trips = int(daily["TOTAL_TRIPS"].sum())
    total_rev = float(daily["TOTAL_REVENUE"].sum())
    avg_fare = round(total_rev / total_trips, 2) if total_trips else 0
    avg_dist = round(
        float((daily["AVG_DISTANCE"] * daily["TOTAL_TRIPS"]).sum()) / total_trips, 1
    ) if total_trips else 0
    avg_dur = round(
        float((daily["AVG_DURATION_MIN"] * daily["TOTAL_TRIPS"]).sum()) / total_trips, 1
    ) if total_trips else 0

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Trips", f"{total_trips:,}")
    k2.metric("Total Revenue", f"${total_rev:,.0f}")
    k3.metric("Avg Fare / Trip", f"${avg_fare:.2f}")
    k4.metric("Avg Distance (mi)", f"{avg_dist}")
    k5.metric("Avg Duration (min)", f"{avg_dur}")

    st.markdown("")

    # Row 1: Daily trend (dual axis) + Payment donut
    col_trend, col_donut = st.columns([3, 1])

    with col_trend:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=daily["PICKUP_DATE"], y=daily["TOTAL_TRIPS"],
            name="Trips", marker_color=COLORS["primary"], opacity=0.7,
            yaxis="y",
        ))
        fig.add_trace(go.Scatter(
            x=daily["PICKUP_DATE"], y=daily["TOTAL_REVENUE"],
            name="Revenue ($)", mode="lines+markers",
            line=dict(color=COLORS["success"], width=2.5),
            marker=dict(size=4), yaxis="y2",
        ))
        fig.update_layout(**base_layout(
            title="Daily Trips & Revenue",
            yaxis=dict(title="Trips", gridcolor=GRID, showgrid=True),
            yaxis2=dict(title="Revenue ($)", overlaying="y", side="right",
                        gridcolor=GRID, showgrid=False),
            legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)"),
            height=370,
        ))
        st.plotly_chart(fig, use_container_width=True)

    with col_donut:
        fig_donut = go.Figure(go.Pie(
            labels=payments["PAYMENT_TYPE_LABEL"],
            values=payments["TOTAL_REVENUE"],
            hole=0.55,
            marker=dict(colors=PALETTE),
            textinfo="label+percent",
            textfont=dict(size=11),
        ))
        fig_donut.update_layout(**base_layout(
            title="Revenue by Payment",
            showlegend=False,
            height=370,
        ))
        st.plotly_chart(fig_donut, use_container_width=True)

    # Row 2: Hourly profile + Borough zones
    col_hourly, col_borough = st.columns(2)

    with col_hourly:
        fig_h = go.Figure(go.Scatter(
            x=hourly_agg["PICKUP_HOUR"], y=hourly_agg["TOTAL_TRIPS"],
            fill="tozeroy", mode="lines",
            line=dict(color=COLORS["secondary"], width=2),
            fillcolor="rgba(6,182,212,0.15)",
        ))
        fig_h.update_layout(**base_layout(
            title="Demand by Hour of Day",
            xaxis=dict(title="Hour", dtick=2, gridcolor=GRID),
            yaxis=dict(title="Total Trips", gridcolor=GRID),
            height=320,
        ))
        st.plotly_chart(fig_h, use_container_width=True)

    with col_borough:
        b = boroughs[~boroughs["BOROUGH"].isin(["N/A", "Unknown"])]
        fig_b = go.Figure(go.Bar(
            y=b["BOROUGH"], x=b["ZONE_COUNT"],
            orientation="h",
            marker_color=COLORS["accent"],
            text=b["ZONE_COUNT"], textposition="outside",
        ))
        fig_b.update_layout(**base_layout(
            title="Taxi Zones by Borough",
            xaxis=dict(title="Zone Count", gridcolor=GRID),
            yaxis=dict(categoryorder="total ascending", gridcolor=GRID),
            height=320,
        ))
        st.plotly_chart(fig_b, use_container_width=True)

# =====================================================================
# Page 2: Hourly Summary
# =====================================================================
elif page == "Hourly Summary":
    st.markdown('<div class="page-header">Hourly Trip Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subheader">Trip volume, revenue, and demand patterns by hour</div>',
                unsafe_allow_html=True)

    hourly = run_query("SELECT * FROM ANALYTICS.V_HOURLY_DEMAND ORDER BY PICKUP_DATE, PICKUP_HOUR")
    daily = run_query("SELECT * FROM ANALYTICS.V_DAILY_TRIP_SUMMARY ORDER BY PICKUP_DATE")

    total_trips = int(daily["TOTAL_TRIPS"].sum())
    total_rev = float(daily["TOTAL_REVENUE"].sum())
    avg_fare = round(total_rev / total_trips, 2) if total_trips else 0
    peak_hour = int(hourly.groupby("PICKUP_HOUR")["TRIP_COUNT"].sum().idxmax())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Trips", f"{total_trips:,}")
    k2.metric("Total Revenue", f"${total_rev:,.0f}")
    k3.metric("Avg Fare / Trip", f"${avg_fare:.2f}")
    k4.metric("Peak Hour", f"{peak_hour}:00")

    st.markdown("")

    # Charts side by side
    c1, c2 = st.columns(2)

    with c1:
        fig_trips = go.Figure(go.Bar(
            x=daily["PICKUP_DATE"], y=daily["TOTAL_TRIPS"],
            marker_color=COLORS["primary"], opacity=0.85,
        ))
        fig_trips.update_layout(**base_layout(
            title="Daily Trip Count", height=350,
            yaxis=dict(title="Trips", gridcolor=GRID),
        ))
        st.plotly_chart(fig_trips, use_container_width=True)

    with c2:
        fig_rev = go.Figure(go.Scatter(
            x=daily["PICKUP_DATE"], y=daily["TOTAL_REVENUE"],
            mode="lines+markers",
            line=dict(color=COLORS["success"], width=2.5),
            marker=dict(size=5),
        ))
        fig_rev.update_layout(**base_layout(
            title="Daily Revenue", height=350,
            yaxis=dict(title="Revenue ($)", gridcolor=GRID),
        ))
        st.plotly_chart(fig_rev, use_container_width=True)

    # Heatmap: hour vs date
    pivot = hourly.pivot_table(index="PICKUP_HOUR", columns="PICKUP_DATE",
                               values="TRIP_COUNT", aggfunc="sum").sort_index()
    fig_heat = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[str(c) for c in pivot.columns],
        y=[f"{h}:00" for h in pivot.index],
        colorscale="Teal",
        colorbar=dict(title="Trips"),
    ))
    fig_heat.update_layout(**base_layout(
        title="Trip Heatmap (Hour x Date)",
        xaxis=dict(title="Date", gridcolor=GRID),
        yaxis=dict(title="Hour of Day", gridcolor=GRID, dtick=1),
        height=450,
    ))
    st.plotly_chart(fig_heat, use_container_width=True)

    with st.expander("View Raw Hourly Data"):
        st.dataframe(hourly, use_container_width=True)

# =====================================================================
# Page 3: Payment Summary
# =====================================================================
elif page == "Payment Summary":
    st.markdown('<div class="page-header">Payment Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subheader">Revenue and trip distribution by payment method</div>',
                unsafe_allow_html=True)

    payments = run_query("SELECT * FROM ANALYTICS.V_PAYMENT_BREAKDOWN")

    top_method = payments.iloc[0]
    k1, k2, k3 = st.columns(3)
    k1.metric("Top Payment Method", top_method["PAYMENT_TYPE_LABEL"])
    k2.metric("Top Method Revenue", f"${float(top_method['TOTAL_REVENUE']):,.0f}")
    k3.metric("Top Method Share", f"{float(top_method['REVENUE_PCT'])}%")

    st.markdown("")

    c1, c2 = st.columns(2)

    with c1:
        fig_donut = go.Figure(go.Pie(
            labels=payments["PAYMENT_TYPE_LABEL"],
            values=payments["TOTAL_REVENUE"],
            hole=0.55,
            marker=dict(colors=PALETTE),
            textinfo="label+percent",
            textfont=dict(size=12),
        ))
        fig_donut.update_layout(**base_layout(
            title="Revenue Share", showlegend=False, height=380,
        ))
        st.plotly_chart(fig_donut, use_container_width=True)

    with c2:
        fig_bar = go.Figure(go.Bar(
            y=payments["PAYMENT_TYPE_LABEL"],
            x=payments["TRIP_COUNT"],
            orientation="h",
            marker_color=PALETTE[:len(payments)],
            text=payments["TRIP_COUNT"].apply(lambda x: f"{x:,}"),
            textposition="outside",
        ))
        fig_bar.update_layout(**base_layout(
            title="Trips by Payment Type",
            xaxis=dict(title="Trip Count", gridcolor=GRID),
            yaxis=dict(categoryorder="total ascending", gridcolor=GRID),
            height=380,
        ))
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("")
    st.dataframe(
        payments.style.format({
            "TRIP_COUNT": "{:,.0f}",
            "TOTAL_REVENUE": "${:,.2f}",
            "TRIP_PCT": "{:.1f}%",
            "REVENUE_PCT": "{:.1f}%",
        }),
        use_container_width=True,
    )

# =====================================================================
# Page 4: Taxi Zone Lookup
# =====================================================================
elif page == "Taxi Zone Lookup":
    st.markdown('<div class="page-header">Taxi Zone Reference</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subheader">NYC taxi zone directory by borough and service zone</div>',
                unsafe_allow_html=True)

    zones = run_query("SELECT * FROM ANALYTICS.V_ZONE_LOOKUP")
    boroughs = run_query("SELECT * FROM ANALYTICS.V_BOROUGH_ZONE_COUNTS")

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Zones", f"{len(zones)}")
    k2.metric("Boroughs", f"{len(boroughs)}")
    k3.metric("Service Zones", f"{zones['SERVICE_ZONE'].nunique()}")

    st.markdown("")

    b = boroughs[~boroughs["BOROUGH"].isin(["N/A", "Unknown"])]
    fig_b = go.Figure(go.Bar(
        x=b["BOROUGH"], y=b["ZONE_COUNT"],
        marker_color=PALETTE[:len(b)],
        text=b["ZONE_COUNT"], textposition="outside",
    ))
    fig_b.update_layout(**base_layout(
        title="Zones per Borough", height=350,
        yaxis=dict(title="Zone Count", gridcolor=GRID),
    ))
    st.plotly_chart(fig_b, use_container_width=True)

    # Filter
    borough_list = ["All"] + sorted(zones["BOROUGH"].unique().tolist())
    selected = st.selectbox("Filter by Borough", borough_list)
    if selected != "All":
        zones = zones[zones["BOROUGH"] == selected]

    st.dataframe(zones, use_container_width=True, height=400)
