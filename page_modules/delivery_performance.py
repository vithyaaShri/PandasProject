"""pages/delivery_performance.py – Delivery Performance Insights"""

import streamlit as st
from db import run_query


def show():
    st.title("📈 Delivery Performance Insights")
    st.divider()

    # ── Avg delivery time per route ───────────────────────────────────────────
    st.subheader("🗺️ Average Delivery Time per Route (Top 20 Slowest)")
    route_perf = run_query("""
        SELECT
            CONCAT(s.origin, ' → ', s.destination) AS route,
            COUNT(*)                               AS shipments,
            ROUND(AVG(DATEDIFF(s.delivery_date, s.order_date)), 2) AS delivery_days,
            r.distance_km
        FROM shipments s
        JOIN routes r ON s.origin = r.origin AND s.destination = r.destination
        WHERE s.status = 'Delivered' AND s.delivery_date IS NOT NULL
        GROUP BY s.origin, s.destination, r.distance_km
        ORDER BY delivery_days DESC
        LIMIT 20
    """)
    st.dataframe(route_perf, use_container_width=True, hide_index=True)
    if not route_perf.empty:
        st.bar_chart(route_perf.set_index("route")["delivery_days"])

    # ── Most delayed routes ───────────────────────────────────────────────────
    st.divider()
    st.subheader("⚠️ Most Delayed Routes (avg delivery > 7 days)")
    delayed = run_query("""
        SELECT
            CONCAT(origin, ' → ', destination) AS route,
            COUNT(*)                            AS delayed_shipments,
            ROUND(AVG(DATEDIFF(delivery_date, order_date)), 1) AS avg_delivery_days
        FROM shipments
        WHERE status = 'Delivered'
          AND DATEDIFF(delivery_date, order_date) > 7
        GROUP BY origin, destination
        ORDER BY avg_delivery_days DESC
        LIMIT 15
    """)
    st.dataframe(delayed, use_container_width=True, hide_index=True)

    # ── Delivery time vs distance ─────────────────────────────────────────────
    st.divider()
    st.subheader("📏 Delivery Time vs Distance (sample of 1,000)")
    scatter = run_query("""
        SELECT
            r.distance_km,
            DATEDIFF(s.delivery_date, s.order_date) AS delivery_days
        FROM shipments s
        JOIN routes r ON s.origin = r.origin AND s.destination = r.destination
        WHERE s.status = 'Delivered' AND s.delivery_date IS NOT NULL
        LIMIT 1000
    """)
    if not scatter.empty:
        st.scatter_chart(scatter, x="distance_km", y="delivery_days",
                         use_container_width=True)

    # ── On-time ratio by origin ───────────────────────────────────────────────
    st.divider()
    st.subheader("📍 On-Time Delivery Rate by Origin City")
    on_time = run_query("""
        SELECT
            origin,
            COUNT(*) AS total,
            SUM(DATEDIFF(delivery_date, order_date) <= 5) AS on_time,
            ROUND(SUM(DATEDIFF(delivery_date, order_date) <= 5) / COUNT(*) * 100, 1) AS on_time_pct
        FROM shipments
        WHERE status = 'Delivered' AND delivery_date IS NOT NULL
        GROUP BY origin
        ORDER BY on_time_pct DESC
    """)
    st.dataframe(on_time, use_container_width=True, hide_index=True)
    st.bar_chart(on_time.set_index("origin")["on_time_pct"])
