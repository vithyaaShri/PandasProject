"""pages/shipment_search.py – Shipment Search & Filtering"""

import streamlit as st
from db import run_query


def show():
    st.title("🔎 Shipment Search & Filtering")
    st.divider()

    # ── Filters ───────────────────────────────────────────────────────────────
    with st.expander("🔧 Filters", expanded=True):
        col1, col2, col3 = st.columns(3)

        shipment_id_input = col1.text_input("Shipment ID", placeholder="e.g. SHP0000001")
        statuses = col2.multiselect(
            "Status",
            ["Delivered", "In Transit", "Cancelled", "Pending"],
            default=[],
        )

        cities = run_query("SELECT DISTINCT origin FROM shipments ORDER BY origin")["origin"].tolist()
        origin = col3.selectbox("Origin City", ["All"] + cities)

        col4, col5, col6 = st.columns(3)
        dest_cities = run_query("SELECT DISTINCT destination FROM shipments ORDER BY destination")["destination"].tolist()
        destination = col4.selectbox("Destination City", ["All"] + dest_cities)

        couriers_df = run_query("SELECT courier_id FROM courier_staff ORDER BY courier_id")
        courier_list = couriers_df["courier_id"].tolist()
        selected_courier = col5.selectbox("Courier", ["All"] + courier_list)

        date_range = col6.date_input(
            "Order Date Range",
            value=[],
            help="Select start and end dates",
        )

    # ── Build query ───────────────────────────────────────────────────────────
    where_clauses = []
    params = []

    if shipment_id_input.strip():
        where_clauses.append("s.shipment_id LIKE %s")
        params.append(f"%{shipment_id_input.strip()}%")

    if statuses:
        placeholders = ", ".join(["%s"] * len(statuses))
        where_clauses.append(f"s.status IN ({placeholders})")
        params.extend(statuses)

    if origin != "All":
        where_clauses.append("s.origin = %s")
        params.append(origin)

    if destination != "All":
        where_clauses.append("s.destination = %s")
        params.append(destination)

    if selected_courier != "All":
        where_clauses.append("s.courier_id = %s")
        params.append(selected_courier)

    if len(date_range) == 2:
        where_clauses.append("s.order_date BETWEEN %s AND %s")
        params.extend([str(date_range[0]), str(date_range[1])])

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    sql = f"""
        SELECT
            s.shipment_id, s.order_date, s.origin, s.destination,
            s.weight, cs.name AS courier_name, s.status, s.delivery_date,
            COALESCE(c.fuel_cost + c.labor_cost + c.misc_cost, 0) AS total_cost
        FROM shipments s
        LEFT JOIN courier_staff cs ON s.courier_id = cs.courier_id
        LEFT JOIN costs c ON s.shipment_id = c.shipment_id
        {where_sql}
        ORDER BY s.order_date DESC
        LIMIT 500
    """

    df = run_query(sql, params if params else None)

    st.subheader(f"📦 Results ({len(df):,} rows shown — max 500)")
    st.dataframe(df, use_container_width=True, hide_index=True)

    # ── Shipment detail ───────────────────────────────────────────────────────
    st.divider()
    st.subheader("📋 Shipment Detail + Tracking Timeline")
    detail_id = st.text_input("Enter exact Shipment ID for full details:")
    if detail_id.strip():
        detail = run_query(
            "SELECT * FROM shipments WHERE shipment_id = %s", [detail_id.strip()]
        )
        if detail.empty:
            st.warning("Shipment not found.")
        else:
            st.dataframe(detail, use_container_width=True, hide_index=True)
            tracking = run_query(
                """SELECT tracking_id, status, timestamp
                   FROM shipment_tracking WHERE shipment_id = %s
                   ORDER BY timestamp""",
                [detail_id.strip()],
            )
            if tracking.empty:
                st.info("No tracking events found for this shipment.")
            else:
                st.subheader("🗺️ Tracking Events")
                st.dataframe(tracking, use_container_width=True, hide_index=True)
