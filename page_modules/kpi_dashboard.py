"""pages/kpi_dashboard.py – Operational KPI Dashboard"""

import streamlit as st
from db import run_query


def show():
    st.title("📊 Operational KPI Dashboard")
    st.divider()

    # ── Core KPIs ─────────────────────────────────────────────────────────────
    kpi = run_query("""
        SELECT
            COUNT(*)                                          AS total_shipments,
            SUM(status = 'Delivered')                        AS delivered,
            SUM(status = 'Cancelled')                        AS cancelled,
            SUM(status = 'In Transit')                       AS in_transit,
            AVG(DATEDIFF(delivery_date, order_date))         AS avg_delivery_days
        FROM shipments
    """).iloc[0]

    cost_kpi = run_query("""
        SELECT SUM(fuel_cost + labor_cost + misc_cost) AS total_cost
        FROM costs
    """).iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📦 Total Shipments",        f"{kpi['total_shipments']:,.0f}")
    c2.metric("✅ Delivered %",            f"{kpi['delivered']/kpi['total_shipments']*100:.1f}%")
    c3.metric("❌ Cancelled %",            f"{kpi['cancelled']/kpi['total_shipments']*100:.1f}%")
    c4.metric("⏱ Avg Delivery (days)",    f"{kpi['avg_delivery_days']:.1f}")
    c5.metric("💰 Total Cost (₹)",        f"₹{cost_kpi['total_cost']:,.0f}")

    st.divider()

    # ── Monthly shipment trend ─────────────────────────────────────────────────
    st.subheader("📅 Monthly Shipment Volume")
    monthly = run_query("""
        SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, COUNT(*) AS shipments
        FROM shipments
        GROUP BY month
        ORDER BY month
    """)
    st.line_chart(monthly.set_index("month")["shipments"])

    # ── Status share ──────────────────────────────────────────────────────────
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📦 Shipments by Status")
        status_df = run_query("""
            SELECT status, COUNT(*) AS count
            FROM shipments GROUP BY status ORDER BY count DESC
        """)
        st.bar_chart(status_df.set_index("status")["count"])

    with col2:
        st.subheader("🚗 Vehicle Type Distribution")
        vehicle_df = run_query("""
            SELECT cs.vehicle_type, COUNT(s.shipment_id) AS shipments
            FROM shipments s
            JOIN courier_staff cs ON s.courier_id = cs.courier_id
            GROUP BY cs.vehicle_type ORDER BY shipments DESC
        """)
        st.bar_chart(vehicle_df.set_index("vehicle_type")["shipments"])

    # ── Weekly trend ──────────────────────────────────────────────────────────
    st.divider()
    st.subheader("📈 Weekly Delivery Trend (Last 12 Weeks)")
    weekly = run_query("""
        SELECT YEARWEEK(order_date,1) AS week, COUNT(*) AS count
        FROM shipments
        WHERE order_date >= DATE_SUB(CURDATE(), INTERVAL 84 DAY)
        GROUP BY week ORDER BY week
    """)
    if not weekly.empty:
        weekly["week"] = weekly["week"].astype(str)
        st.area_chart(weekly.set_index("week")["count"])
