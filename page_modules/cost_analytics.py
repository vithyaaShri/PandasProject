"""pages/cost_analytics.py – Cost Analytics"""

import streamlit as st
from db import run_query


def show():
    st.title("💰 Cost Analytics")
    st.divider()

    # ── Summary KPIs ──────────────────────────────────────────────────────────
    cost_summary = run_query("""
        SELECT
            ROUND(SUM(fuel_cost), 2)                         AS total_fuel,
            ROUND(SUM(labor_cost), 2)                        AS total_labor,
            ROUND(SUM(misc_cost), 2)                         AS total_misc,
            ROUND(SUM(fuel_cost + labor_cost + misc_cost), 2) AS total_cost,
            ROUND(AVG(fuel_cost + labor_cost + misc_cost), 2) AS avg_cost
        FROM costs
    """).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Cost",  f"₹{cost_summary['total_cost']:,.0f}")
    c2.metric("⛽ Fuel",        f"₹{cost_summary['total_fuel']:,.0f}")
    c3.metric("👷 Labor",       f"₹{cost_summary['total_labor']:,.0f}")
    c4.metric("📦 Avg per Shipment", f"₹{cost_summary['avg_cost']:,.2f}")

    st.divider()

    # ── Cost breakdown ────────────────────────────────────────────────────────
    st.subheader("📊 Fuel vs Labor vs Misc Breakdown")
    breakdown = {
        "Fuel":  float(cost_summary["total_fuel"]),
        "Labor": float(cost_summary["total_labor"]),
        "Misc":  float(cost_summary["total_misc"]),
    }
    import pandas as pd
    bd_df = pd.DataFrame(list(breakdown.items()), columns=["Category", "Amount"])
    st.bar_chart(bd_df.set_index("Category")["Amount"])

    # ── Cost per route ────────────────────────────────────────────────────────
    st.divider()
    st.subheader("🗺️ Total Cost per Route (Top 15)")
    route_cost = run_query("""
        SELECT
            CONCAT(s.origin, ' → ', s.destination) AS route,
            COUNT(*)                                AS shipments,
            ROUND(SUM(c.fuel_cost + c.labor_cost + c.misc_cost), 2) AS total_cost,
            ROUND(AVG(c.fuel_cost + c.labor_cost + c.misc_cost), 2) AS avg_cost
        FROM costs c
        JOIN shipments s ON c.shipment_id = s.shipment_id
        GROUP BY s.origin, s.destination
        ORDER BY total_cost DESC
        LIMIT 15
    """)
    st.dataframe(route_cost, use_container_width=True, hide_index=True)
    st.bar_chart(route_cost.set_index("route")["total_cost"])

    # ── High-cost shipments ───────────────────────────────────────────────────
    st.divider()
    st.subheader("🔺 Top 20 High-Cost Shipments")
    high_cost = run_query("""
        SELECT
            c.shipment_id,
            s.origin, s.destination, s.weight, s.status,
            ROUND(c.fuel_cost + c.labor_cost + c.misc_cost, 2) AS total_cost
        FROM costs c
        JOIN shipments s ON c.shipment_id = s.shipment_id
        ORDER BY total_cost DESC
        LIMIT 20
    """)
    st.dataframe(high_cost, use_container_width=True, hide_index=True)

    # ── Cost vs weight ────────────────────────────────────────────────────────
    st.divider()
    st.subheader("⚖️ Cost vs Weight (sample 2,000)")
    scatter = run_query("""
        SELECT s.weight,
               ROUND(c.fuel_cost + c.labor_cost + c.misc_cost, 2) AS total_cost
        FROM costs c
        JOIN shipments s ON c.shipment_id = s.shipment_id
        LIMIT 2000
    """)
    if not scatter.empty:
        st.scatter_chart(scatter, x="weight", y="total_cost", use_container_width=True)
