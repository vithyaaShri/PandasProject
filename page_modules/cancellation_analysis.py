"""pages/cancellation_analysis.py – Cancellation Pattern Analysis"""

import streamlit as st
from db import run_query


def show():
    st.title("❌ Cancellation Analysis")
    st.divider()

    # ── Overall rate ──────────────────────────────────────────────────────────
    total = run_query("SELECT COUNT(*) AS n FROM shipments").iloc[0]["n"]
    cancelled = run_query("SELECT COUNT(*) AS n FROM shipments WHERE status='Cancelled'").iloc[0]["n"]

    c1, c2, c3 = st.columns(3)
    c1.metric("❌ Total Cancelled",    f"{cancelled:,}")
    c2.metric("📦 Overall Rate",       f"{cancelled/total*100:.2f}%")
    c3.metric("✅ Non-cancelled",      f"{total - cancelled:,}")

    st.divider()

    # ── Cancellation by origin ────────────────────────────────────────────────
    st.subheader("📍 Cancellation Rate by Origin City")
    by_origin = run_query("""
        SELECT
            origin,
            COUNT(*) AS total,
            SUM(status = 'Cancelled') AS cancelled,
            ROUND(SUM(status = 'Cancelled') / COUNT(*) * 100, 2) AS cancel_pct
        FROM shipments
        GROUP BY origin
        ORDER BY cancel_pct DESC
    """)
    st.dataframe(by_origin, use_container_width=True, hide_index=True)
    st.bar_chart(by_origin.set_index("origin")["cancel_pct"])

    # ── Cancellation by courier ───────────────────────────────────────────────
    st.divider()
    st.subheader("👤 Cancellation Rate by Courier (Top 15 worst)")
    by_courier = run_query("""
        SELECT
            cs.name AS courier,
            COUNT(*) AS total,
            SUM(s.status = 'Cancelled') AS cancelled,
            ROUND(SUM(s.status = 'Cancelled') / COUNT(*) * 100, 2) AS cancel_pct
        FROM shipments s
        JOIN courier_staff cs ON s.courier_id = cs.courier_id
        GROUP BY cs.courier_id, cs.name
        HAVING total >= 50
        ORDER BY cancel_pct DESC
        LIMIT 15
    """)
    st.dataframe(by_courier, use_container_width=True, hide_index=True)
    st.bar_chart(by_courier.set_index("courier")["cancel_pct"])

    # ── Monthly cancellation trend ────────────────────────────────────────────
    st.divider()
    st.subheader("📅 Monthly Cancellation Trend")
    monthly = run_query("""
        SELECT
            DATE_FORMAT(order_date, '%Y-%m') AS month,
            COUNT(*) AS total,
            SUM(status = 'Cancelled') AS cancelled,
            ROUND(SUM(status = 'Cancelled') / COUNT(*) * 100, 2) AS cancel_pct
        FROM shipments
        GROUP BY month
        ORDER BY month
    """)
    st.line_chart(monthly.set_index("month")["cancel_pct"])

    # ── Cancellation by destination ───────────────────────────────────────────
    st.divider()
    st.subheader("🏙️ Cancellation Rate by Destination City")
    by_dest = run_query("""
        SELECT
            destination,
            COUNT(*) AS total,
            SUM(status = 'Cancelled') AS cancelled,
            ROUND(SUM(status = 'Cancelled') / COUNT(*) * 100, 2) AS cancel_pct
        FROM shipments
        GROUP BY destination
        ORDER BY cancel_pct DESC
    """)
    st.dataframe(by_dest, use_container_width=True, hide_index=True)
