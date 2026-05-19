"""pages/warehouse_insights.py – Warehouse Capacity & Traffic Insights"""

import streamlit as st
from db import run_query


def show():
    st.title("🏭 Warehouse Insights")
    st.divider()

    # ── Warehouse overview ────────────────────────────────────────────────────
    st.subheader("📋 All Warehouses")
    warehouses = run_query("""
        SELECT warehouse_id, city, state, capacity
        FROM warehouses
        ORDER BY capacity DESC
    """)
    st.dataframe(warehouses, use_container_width=True, hide_index=True)

    # ── Capacity by city ──────────────────────────────────────────────────────
    st.divider()
    st.subheader("🏙️ Total Capacity by City")
    by_city = run_query("""
        SELECT city, SUM(capacity) AS total_capacity, COUNT(*) AS warehouse_count
        FROM warehouses
        GROUP BY city
        ORDER BY total_capacity DESC
    """)
    st.dataframe(by_city, use_container_width=True, hide_index=True)
    st.bar_chart(by_city.set_index("city")["total_capacity"])

    # ── High-traffic cities (by shipment origin/dest) ─────────────────────────
    st.divider()
    st.subheader("📦 High-Traffic Warehouse Cities (Shipment Volume)")
    traffic = run_query("""
        SELECT city, total_capacity, warehouse_count,
               COALESCE(origin_vol, 0) + COALESCE(dest_vol, 0) AS shipment_traffic
        FROM (
            SELECT
                w.city,
                SUM(w.capacity) AS total_capacity,
                COUNT(w.warehouse_id) AS warehouse_count,
                COUNT(CASE WHEN s.origin = w.city THEN 1 END) AS origin_vol,
                COUNT(CASE WHEN s.destination = w.city THEN 1 END) AS dest_vol
            FROM warehouses w
            LEFT JOIN shipments s
                ON s.origin = w.city OR s.destination = w.city
            GROUP BY w.city
        ) t
        ORDER BY shipment_traffic DESC
    """)
    st.dataframe(traffic, use_container_width=True, hide_index=True)
    st.bar_chart(traffic.set_index("city")["shipment_traffic"])

    # ── Capacity by state ─────────────────────────────────────────────────────
    st.divider()
    st.subheader("🗺️ Warehouse Capacity by State")
    by_state = run_query("""
        SELECT state, SUM(capacity) AS total_capacity, COUNT(*) AS warehouse_count
        FROM warehouses
        GROUP BY state
        ORDER BY total_capacity DESC
    """)
    st.dataframe(by_state, use_container_width=True, hide_index=True)
    st.bar_chart(by_state.set_index("state")["total_capacity"])
