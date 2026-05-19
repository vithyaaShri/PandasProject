"""
Smart Logistics Management & Analytics Platform
app.py - Streamlit entry point
Run: streamlit run app.py
"""
import streamlit as st

st.set_page_config(
    page_title="Smart Logistics Platform",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    [data-testid="stSidebar"] { background: #1a1a2e; }
    [data-testid="stSidebar"] * { color: #e0e0e0 !important; }
    h1, h2, h3 { color: #1e3c72; }
    .stDataFrame { border-radius: 8px; }
    .stMetric label { color: #a0c4ff !important; font-size: 13px; }
</style>
""", unsafe_allow_html=True)

st.sidebar.image("https://img.icons8.com/fluency/96/delivery.png", width=80)
st.sidebar.title("🚚 Smart Logistics")
st.sidebar.caption("Management & Analytics Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Overview",
        "🔎 Shipment Search",
        "📊 KPI Dashboard",
        "📈 Delivery Performance",
        "👤 Courier Performance",
        "💰 Cost Analytics",
        "❌ Cancellation Analysis",
        "🏭 Warehouse Insights",
    ],
)

st.sidebar.divider()
st.sidebar.caption("© 2025 Smart Logistics Platform")

if page == "🏠 Overview":
    from page_modules import overview
    overview.show()
elif page == "🔎 Shipment Search":
    from page_modules import shipment_search
    shipment_search.show()
elif page == "📊 KPI Dashboard":
    from page_modules import kpi_dashboard
    kpi_dashboard.show()
elif page == "📈 Delivery Performance":
    from page_modules import delivery_performance
    delivery_performance.show()
elif page == "👤 Courier Performance":
    from page_modules import courier_performance
    courier_performance.show()
elif page == "💰 Cost Analytics":
    from page_modules import cost_analytics
    cost_analytics.show()
elif page == "❌ Cancellation Analysis":
    from page_modules import cancellation_analysis
    cancellation_analysis.show()
elif page == "🏭 Warehouse Insights":
    from page_modules import warehouse_insights
    warehouse_insights.show()