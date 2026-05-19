"""pages/overview.py – Home / Overview page"""

import streamlit as st
from db import run_query


def show():
    st.title("🚚 Smart Logistics Management & Analytics Platform")
    st.markdown("Real-time operational intelligence for modern logistics operations.")
    st.divider()

    # ── Quick stats ──────────────────────────────────────────────────────────
    col1, col2, col3, col4, col5 = st.columns(5)

    total = run_query("SELECT COUNT(*) AS n FROM shipments").iloc[0]["n"]
    delivered = run_query("SELECT COUNT(*) AS n FROM shipments WHERE status='Delivered'").iloc[0]["n"]
    cancelled = run_query("SELECT COUNT(*) AS n FROM shipments WHERE status='Cancelled'").iloc[0]["n"]
    in_transit = run_query("SELECT COUNT(*) AS n FROM shipments WHERE status='In Transit'").iloc[0]["n"]
    couriers = run_query("SELECT COUNT(*) AS n FROM courier_staff").iloc[0]["n"]

    col1.metric("📦 Total Shipments",    f"{total:,}")
    col2.metric("✅ Delivered",           f"{delivered:,}", f"{delivered/total*100:.1f}%")
    col3.metric("🚛 In Transit",          f"{in_transit:,}")
    col4.metric("❌ Cancelled",           f"{cancelled:,}", f"-{cancelled/total*100:.1f}%")
    col5.metric("👤 Active Couriers",     f"{couriers:,}")

    st.divider()

    # ── Recent shipments ──────────────────────────────────────────────────────
    st.subheader("🕒 Recent Shipments (Last 10)")
    recent = run_query("""
        SELECT shipment_id, order_date, origin, destination,
               weight, status, delivery_date
        FROM shipments
        ORDER BY order_date DESC
        LIMIT 10
    """)
    st.dataframe(recent, use_container_width=True, hide_index=True)

    # ── Status breakdown ──────────────────────────────────────────────────────
    st.divider()
    st.subheader("📊 Shipment Status Breakdown")
    status_df = run_query("""
        SELECT status, COUNT(*) AS count
        FROM shipments
        GROUP BY status
        ORDER BY count DESC
    """)
    st.bar_chart(status_df.set_index("status")["count"])
