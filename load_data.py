"""
load_all_formats.py
Loads ALL your uploaded files into MySQL with EDA + Null Handling:
- courier_staff.csv      (CSV)
- routes.csv             (CSV)
- costs.csv              (CSV)
- shipments.json         (JSON)
- warehouses.json        (JSON)
- shipment_tracking.xlsx (XLSX)
 
Place this file in smart_logistics/ folder.
Place all data files in smart_logistics/data/ folder.
Run: python load_all_formats.py
"""
 
import os
import json
import pandas as pd
import numpy as np
import mysql.connector
from mysql.connector import Error
 
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "root",
    "database": "smart_logistics",
}
 
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
 
FILES = {
    "courier_staff":     ("courier_staff.csv",      "csv"),
    "routes":            ("routes.csv",             "csv"),
    "costs":             ("costs.csv",              "csv"),
    "warehouses":        ("warehouses.json",         "json"),
    "shipments":         ("shipments.json",          "json"),
    "shipment_tracking": ("shipment_tracking.xlsx",  "xlsx"),
}
 
# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1: LOAD FILE
# ═══════════════════════════════════════════════════════════════════════════════
def load_file(filename, filetype):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        print(f"  ⚠️  Not found: {path}")
        return None
    print(f"  📂 Reading [{filetype.upper()}]: {filename}")
    if filetype == "csv":
        return pd.read_csv(path)
    elif filetype == "json":
        with open(path, encoding="utf-8") as f:
            return pd.DataFrame(json.load(f))
    elif filetype == "xlsx":
        return pd.read_excel(path, engine="openpyxl")
    return None
 
# ═══════════════════════════════════════════════════════════════════════════════
# STEP 2: EDA
# ═══════════════════════════════════════════════════════════════════════════════
def perform_eda(df, table_name):
    print(f"\n{'='*60}")
    print(f"  EDA: {table_name.upper()}")
    print(f"{'='*60}")
    print(f"  Shape     : {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"  Columns   : {list(df.columns)}")
 
    nulls = df.isnull().sum()
    print(f"\n  Null Check:")
    for col in df.columns:
        if nulls[col] > 0:
            pct = nulls[col] / len(df) * 100
            print(f"    ⚠️  {col}: {nulls[col]:,} nulls ({pct:.1f}%)")
        else:
            print(f"    ✅ {col}: No nulls")
 
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if num_cols:
        print(f"\n  Numeric Stats:")
        print(df[num_cols].describe().round(2).to_string())
 
    cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
    if cat_cols:
        print(f"\n  Categorical Unique Counts:")
        for col in cat_cols:
            print(f"    {col}: {df[col].nunique()} unique values")
 
    dupes = df.duplicated().sum()
    print(f"\n  Duplicates: {dupes:,}")
    return nulls
 
# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3: NULL HANDLING
# ═══════════════════════════════════════════════════════════════════════════════
def handle_nulls(df, table_name):
    print(f"\n  Null Handling for: {table_name}")
    original = len(df)
 
    for col in df.columns:
        null_count = df[col].isnull().sum()
        if null_count == 0:
            continue
        dtype = df[col].dtype
 
        if col == "delivery_date":
            print(f"    📅 {col}: {null_count:,} nulls kept as NULL (valid for non-delivered)")
 
        elif dtype in [np.float64, np.int64]:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"    🔢 {col}: {null_count:,} nulls → median ({median_val:.2f})")
 
        elif dtype == object:
            df[col] = df[col].fillna("Unknown")
            print(f"    📝 {col}: {null_count:,} nulls → 'Unknown'")
 
        elif "datetime" in str(dtype):
            before = len(df)
            df = df.dropna(subset=[col])
            print(f"    📅 {col}: dropped {before-len(df):,} invalid rows")
 
    df = df.drop_duplicates()
    removed = original - len(df)
    if removed > 0:
        print(f"    🗑️  Removed {removed:,} duplicates")
    print(f"    ✅ Clean shape: {df.shape[0]:,} rows")
    return df
 
# ═══════════════════════════════════════════════════════════════════════════════
# STEP 4: CLEAN DATA TYPES
# ═══════════════════════════════════════════════════════════════════════════════
def clean_datatypes(df, table_name):
    print(f"\n  Cleaning types for: {table_name}")
 
    if table_name == "shipments":
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce").dt.date
        df["weight"]     = pd.to_numeric(df["weight"], errors="coerce")
        median_w = df["weight"].median()
        df["weight"] = df["weight"].fillna(median_w)
        if "delivery_date" in df.columns:
            df["delivery_date"] = pd.to_datetime(
                df["delivery_date"], errors="coerce").dt.date
        print(f"    ✅ order_date, delivery_date → date | weight → float (median {median_w:.2f})")
 
    elif table_name == "costs":
        for col in ["fuel_cost","labor_cost","misc_cost"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"    ✅ {col} → float (nulls → median {median_val:.2f})")
 
    elif table_name == "courier_staff":
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        median_rating = df["rating"].median()
        df["rating"] = df["rating"].fillna(median_rating)
        print(f"    ✅ rating → float (nulls → median {median_rating:.2f})")
 
    elif table_name == "routes":
        df["distance_km"]    = pd.to_numeric(df["distance_km"],    errors="coerce")
        df["avg_time_hours"] = pd.to_numeric(df["avg_time_hours"], errors="coerce")
        median_dist = df["distance_km"].median()
        median_time = df["avg_time_hours"].median()
        df["distance_km"]    = df["distance_km"].fillna(median_dist)
        df["avg_time_hours"] = df["avg_time_hours"].fillna(median_time)
        print(f"    ✅ distance_km → float (median {median_dist:.2f})")
        print(f"    ✅ avg_time_hours → float (median {median_time:.2f})")
 
    elif table_name == "warehouses":
        df["capacity"] = pd.to_numeric(df["capacity"], errors="coerce")
        median_cap = df["capacity"].median()
        df["capacity"] = df["capacity"].fillna(median_cap).astype(int)
        print(f"    ✅ capacity → int (nulls → median {median_cap:.0f})")
 
    elif table_name == "shipment_tracking":
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.dropna(subset=["timestamp"])
        df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        print(f"    ✅ timestamp → datetime string")
 
    return df
 
# ═══════════════════════════════════════════════════════════════════════════════
# STEP 5: INSERT INTO MYSQL
# ═══════════════════════════════════════════════════════════════════════════════
def batch_insert(cursor, conn, table, df, batch=5000):
    cols = list(df.columns)
    ph   = ", ".join(["%s"] * len(cols))
    sql  = f"INSERT IGNORE INTO {table} ({', '.join(cols)}) VALUES ({ph})"
    total = 0
    for i in range(0, len(df), batch):
        chunk = df.iloc[i:i+batch]
        data  = []
        for row in chunk.itertuples(index=False):
            data.append(tuple(
                None if (
                    v is None or
                    (isinstance(v, float) and np.isnan(v)) or
                    str(v) in ["NaT","nan","None"]
                ) else v
                for v in row
            ))
        cursor.executemany(sql, data)
        conn.commit()
        total += len(chunk)
        print(f"    Inserted {total:,}/{len(df):,} rows...", end="\r")
    print()
 
# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    print("\n" + "="*60)
    print("  SMART LOGISTICS — MULTI-FORMAT DATA LOADER")
    print("  Formats: CSV + JSON + XLSX | EDA + Null Handling")
    print("="*60)
 
    try:
        conn   = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("\n✅ Connected to MySQL")
    except Error as e:
        print(f"❌ Connection failed: {e}")
        return
 
    print("\n🗑️  Clearing old data...")
    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
    for table in ["costs","shipment_tracking","shipments","warehouses","routes","courier_staff"]:
        cursor.execute(f"TRUNCATE TABLE {table}")
        print(f"   ✅ Cleared: {table}")
    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    conn.commit()
 
    load_order = ["courier_staff","routes","warehouses","shipments","shipment_tracking","costs"]
 
    for table in load_order:
        filename, filetype = FILES[table]
        print(f"\n{'─'*60}")
        print(f"📂 Processing [{filetype.upper()}]: {filename} → {table}")
 
        df = load_file(filename, filetype)
        if df is None:
            continue
 
        perform_eda(df, table)
        df = handle_nulls(df, table)
        df = clean_datatypes(df, table)
 
        print(f"\n  📥 Inserting into MySQL: {table}")
        try:
            batch_insert(cursor, conn, table, df)
            print(f"  ✅ {table}: {len(df):,} rows loaded!")
        except Error as e:
            print(f"  ❌ Insert error: {e}")
 
    cursor.close()
    conn.close()
    print("\n" + "="*60)
    print("  🎉 ALL FILES LOADED SUCCESSFULLY!")
    print("  CSV + JSON + XLSX → MySQL with EDA & Null Handling")
    print("="*60)
 
if __name__ == "__main__":
    main()