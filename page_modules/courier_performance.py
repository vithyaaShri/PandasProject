"""pages/courier_performance.py – Courier Performance Analytics"""

import streamlit as st
from db import run_query


def show():
    st.title("👤 Courier Performance")
    st.divider()

    # ── Top couriers by shipments ─────────────────────────────────────────────
    st.subheader("🏆 Top 15 Couriers by Shipments Handled")
    top_couriers = run_query("""
        SELECT
            cs.courier_id,
            cs.name,
            cs.vehicle_type,
            cs.rating,
            COUNT(s.shipment_id)  AS total_shipments,
            SUM(s.status = 'Delivered') AS delivered,
            ROUND(SUM(s.status = 'Delivered') / COUNT(s.shipment_id) * 100, 1) AS delivery_rate
        FROM courier_staff cs
        LEFT JOIN shipments s ON cs.courier_id = s.courier_id
        GROUP BY cs.courier_id, cs.name, cs.vehicle_type, cs.rating
        ORDER BY total_shipments DESC
        LIMIT 15
    """)
    st.dataframe(top_couriers, use_container_width=True, hide_index=True)

    # ── On-time delivery % ────────────────────────────────────────────────────
    st.divider()
    st.subheader("⏱️ On-Time Delivery % (delivered ≤ 5 days)")
    on_time = run_query("""
        SELECT
            cs.name AS courier,
            COUNT(*) AS total,
            SUM(DATEDIFF(s.delivery_date, s.order_date) <= 5) AS on_time,
            ROUND(SUM(DATEDIFF(s.delivery_date, s.order_date) <= 5)
                  / COUNT(*) * 100, 1) AS on_time_pct
        FROM shipments s
        JOIN courier_staff cs ON s.courier_id = cs.courier_id
        WHERE s.status = 'Delivered' AND s.delivery_date IS NOT NULL
        GROUP BY cs.courier_id, cs.name
        ORDER BY on_time_pct DESC
        LIMIT 15
    """)
    st.dataframe(on_time, use_container_width=True, hide_index=True)
    st.bar_chart(on_time.set_index("courier")["on_time_pct"])

    # ── Avg rating by vehicle type ────────────────────────────────────────────
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🚗 Avg Rating by Vehicle Type")
        veh = run_query("""
            SELECT vehicle_type, ROUND(AVG(rating), 2) AS avg_rating, COUNT(*) AS couriers
            FROM courier_staff GROUP BY vehicle_type ORDER BY avg_rating DESC
        """)
        st.dataframe(veh, use_container_width=True, hide_index=True)
        st.bar_chart(veh.set_index("vehicle_type")["avg_rating"])

    with col2:
        st.subheader("⭐ Rating Distribution")
        rating_dist = run_query("""
            SELECT FLOOR(rating) AS rating_floor, COUNT(*) AS count
            FROM courier_staff GROUP BY rating_floor ORDER BY rating_floor
        """)
        rating_dist["rating_floor"] = rating_dist["rating_floor"].astype(str)
        st.bar_chart(rating_dist.set_index("rating_floor")["count"])

    # ── Courier lookup ────────────────────────────────────────────────────────
    st.divider()
    st.subheader("🔍 Individual Courier Lookup")
    cid = st.text_input("Enter Courier ID (e.g. C0001):")
    if cid.strip():
        info = run_query(
            "SELECT * FROM courier_staff WHERE courier_id = %s", [cid.strip()]
        )
        if info.empty:
            st.warning("Courier not found.")
        else:
            st.dataframe(info, use_container_width=True, hide_index=True)
            recent = run_query("""
                SELECT shipment_id, order_date, origin, destination, status, delivery_date
                FROM shipments WHERE courier_id = %s ORDER BY order_date DESC LIMIT 20
            """, [cid.strip()])
            st.subheader("Recent Deliveries")
            st.dataframe(recent, use_container_width=True, hide_index=True)
