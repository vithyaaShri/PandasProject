"""
db.py - MySQL connection & query helpers
"""
import mysql.connector
import pandas as pd
import streamlit as st

DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "root",
    "database": "smart_logistics",
}

@st.cache_resource(show_spinner=False)
def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as e:
        st.error(f"Database connection failed: {e}")
        st.stop()

def run_query(sql: str, params=None) -> pd.DataFrame:
    conn = get_connection()
    try:
        return pd.read_sql(sql, conn, params=params)
    except Exception:
        conn.reconnect(attempts=3, delay=1)
        return pd.read_sql(sql, conn, params=params)