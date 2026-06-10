import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.api import get_stats, get_analytics
from utils.auth import check_admin_login

st.set_page_config(
    page_title="Dashboard — SARA Admin",
    page_icon=":material/bar_chart:",
    layout="wide",
)

# Enforce Admin Authentication
check_admin_login()

st.title(":material/bar_chart: Dashboard Analitik")
st.caption("Ringkasan performa reservasi Rasa Nusantara")


# ─── Load data ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_data():
    return get_stats(), get_analytics()


with st.spinner("Memuat data..."):
    try:
        stats, analytics = load_data()
    except Exception as e:
        st.error(f"Gagal memuat data dari backend: {e}")
        st.info("Pastikan backend FastAPI sudah berjalan di http://localhost:8000")
        st.stop()


# ─── KPI Cards ────────────────────────────────────────────────────────────────
st.subheader("Ringkasan")
k1, k2, k3, k4, k5, k6 = st.columns(6)

k1.metric("Total Reservasi", stats["total_reservations"])
k2.metric("Pending", stats["pending_reservations"])
k3.metric("Terkonfirmasi", stats["confirmed_reservations"])
k4.metric("Dibatalkan", stats["cancelled_reservations"])
k5.metric("No-Show", stats["no_show_reservations"])
k6.metric("Hari Ini", stats["today_reservations"])

st.markdown("---")

r1, r2, r3 = st.columns(3)
r1.metric("Total Pendapatan", f"Rp {stats['total_revenue']:,.0f}")
r2.metric(
    "Rating Rata-rata",
    f"{stats['avg_rating']:.1f} ★" if stats.get("avg_rating") else "—",
)
r3.metric(
    "Meja Tersedia",
    f"{stats['available_tables']} / {stats['total_tables']}",
)

st.markdown("---")


# ─── Charts ───────────────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

# 1. Tren reservasi harian
with col_left:
    st.subheader("Tren Reservasi Harian")
    daily = analytics.get("daily_trend", [])
    if daily:
        df_daily = pd.DataFrame(daily)
        fig = px.line(
            df_daily,
            x="date",
            y="count",
            markers=True,
            labels={"date": "Tanggal", "count": "Jumlah Reservasi"},
            color_discrete_sequence=["#FF6B35"],
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data harian.")

# 2. Distribusi status
with col_right:
    st.subheader("Distribusi Status Reservasi")
    status_data = analytics.get("status_distribution", [])
    if status_data:
        df_status = pd.DataFrame(status_data)
        STATUS_COLORS = {
            "pending": "#FFA500",
            "confirmed": "#28A745",
            "cancelled": "#DC3545",
            "completed": "#007BFF",
            "no_show": "#6C757D",
        }
        colors = [STATUS_COLORS.get(s, "#999") for s in df_status["status"]]
        fig = px.pie(
            df_status,
            names="status",
            values="count",
            color_discrete_sequence=colors,
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data status.")

st.markdown("---")
col_mid_left, col_mid_right = st.columns(2)

# 3. Distribusi per area
with col_mid_left:
    st.subheader("Reservasi per Area")
    area_data = analytics.get("area_distribution", [])
    if area_data:
        df_area = pd.DataFrame(area_data)
        fig = px.bar(
            df_area,
            x="area",
            y="count",
            labels={"area": "Area", "count": "Jumlah"},
            color="area",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data area.")

# 4. Distribusi channel booking
with col_mid_right:
    st.subheader("Channel Pemesanan")
    channel_data = analytics.get("channel_distribution", [])
    if channel_data:
        df_channel = pd.DataFrame(channel_data)
        fig = px.bar(
            df_channel,
            x="channel",
            y="count",
            labels={"channel": "Channel", "count": "Jumlah"},
            color="channel",
            color_discrete_sequence=px.colors.qualitative.Pastel,
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data channel.")

st.markdown("---")
col_bot_left, col_bot_right = st.columns(2)

# 5. Tren bulanan
with col_bot_left:
    st.subheader("Tren Bulanan")
    monthly = analytics.get("monthly_trend", [])
    if monthly:
        df_monthly = pd.DataFrame(monthly)
        fig = px.bar(
            df_monthly,
            x="month",
            y="count",
            labels={"month": "Bulan", "count": "Jumlah Reservasi"},
            color_discrete_sequence=["#6C63FF"],
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data bulanan.")

# 6. Revenue per channel
with col_bot_right:
    st.subheader("Pendapatan per Channel")
    revenue_data = analytics.get("revenue_by_channel", [])
    if revenue_data:
        df_rev = pd.DataFrame(revenue_data)
        fig = px.bar(
            df_rev,
            x="channel",
            y="revenue",
            labels={"channel": "Channel", "revenue": "Pendapatan (Rp)"},
            color="channel",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_layout(margin=dict(t=10, b=10), height=300, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data pendapatan.")

# Occasion distribution (bonus)
occasion_data = analytics.get("occasion_distribution", [])
if occasion_data:
    st.markdown("---")
    st.subheader("Distribusi Acara (Occasion)")
    df_occ = pd.DataFrame(occasion_data)
    fig = px.bar(
        df_occ,
        x="occasion",
        y="count",
        labels={"occasion": "Acara", "count": "Jumlah"},
        color_discrete_sequence=["#FF6B35"],
    )
    fig.update_layout(margin=dict(t=10, b=10), height=280)
    st.plotly_chart(fig, use_container_width=True)
