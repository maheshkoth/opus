import pandas as pd
import sqlite3
import os
import re
import logging
from contextlib import closing
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Database and Source File Path Configuration ---
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # This is the 'myproject' folder
DATA_DIR = os.path.join(BASE_DIR, 'data')
DEFAULT_XLSX_PATH = os.path.join(BASE_DIR, 'uploads', 'DataSet_Hackathon.xlsx')
DB_PATH = os.path.join(DATA_DIR, 'DataSet_Hackathon.db')

os.makedirs(DATA_DIR, exist_ok=True)

def clean_name(name):
    """Cleans a string to be a valid SQL table or column name."""
    if not isinstance(name, str):
        name = str(name)
    name = re.sub(r'\s+Table$', '', name, flags=re.IGNORECASE)
    name = name.strip()
    name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    name = name.lower()
    return name

def create_database_from_default_xlsx():
    """
    Creates or overwrites the SQLite database using the hardcoded XLSX file.
    This is the core function that will run on startup.
    """
    if not os.path.exists(DEFAULT_XLSX_PATH):
        logging.error(f"Default data file not found at {DEFAULT_XLSX_PATH}")
        return False
    
    try:
        logging.info(f"Creating database from hardcoded file: {DEFAULT_XLSX_PATH}")
        
        # Use a context manager for the ExcelFile to ensure it's always closed
        with pd.ExcelFile(DEFAULT_XLSX_PATH) as xls:
            with sqlite3.connect(DB_PATH) as conn:
                for sheet_name in xls.sheet_names:
                    table_name = clean_name(sheet_name)
                    if not table_name or table_name == 'readme':
                        continue
                    logging.info(f"Reading sheet '{sheet_name}' into table '{table_name}'")
                    df = pd.read_excel(xls, sheet_name=sheet_name)
                    # Fill NaN values to avoid SQLite NULL issues
                    df = df.fillna('Unknown')
                    df.columns = [clean_name(col) for col in df.columns]
                    df.to_sql(table_name, conn, if_exists='replace', index=False)
        logging.info("Database created successfully from hardcoded file.")
        return True
    except Exception as e:
        logging.error(f"Failed to create database from XLSX: {e}", exc_info=True)
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        return False

def has_data():
    """Checks if a valid, non-empty database file exists."""
    return os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 1024

def execute_query(query, params=()):
    """A robust function to execute any SQL query and fetch results safely."""
    if not has_data():
        return [], []
    try:
        with sqlite3.connect(DB_PATH) as conn:
            with closing(conn.cursor()) as cursor:
                cursor.execute(query, params)
                data = cursor.fetchall()
                columns = [description[0] for description in cursor.description] if cursor.description else []
                return data, columns
    except sqlite3.Error as e:
        logging.error(f"SQL Error executing query:\n{query}\nParams: {params}\nError: {e}")
        return [], []

def get_db_schema():
    """Retrieves the schema of all tables and columns for the AI to understand the data."""
    if not has_data():
        return "No database loaded. Please ensure DataSet_Hackathon.xlsx is in the uploads folder."
    
    tables_query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    tables, _ = execute_query(tables_query)
    if not tables:
        return "Database is empty."
    
    schema_str = "DATABASE SCHEMA:\n"
    for table in tables:
        table_name = table[0]
        schema_str += f"\n-- Table: {table_name}\n"
        columns_query = f"PRAGMA table_info('{table_name}');"
        columns, _ = execute_query(columns_query)
        for column in columns:
            schema_str += f"   - {column[1]} ({column[2]})\n"
    return schema_str

# --- DASHBOARD-SPECIFIC QUERIES ---

def get_dashboard_kpis():
    """Fetches the 4 Key Performance Indicators for the top of the dashboard."""
    candidates_query = "SELECT COUNT(DISTINCT subject_id) as count FROM subject;"
    cleared_query = "SELECT COUNT(*) as count FROM search_status WHERE lower(status) LIKE '%found%';"
    issues_query = "SELECT COUNT(*) as count FROM search_status WHERE lower(status) NOT LIKE '%found%' AND lower(status) NOT LIKE '%pending%';"
    pending_query = "SELECT COUNT(*) as count FROM search_status WHERE lower(status) LIKE '%pending%';"
    
    candidates, _ = execute_query(candidates_query)
    cleared, _ = execute_query(cleared_query)
    issues, _ = execute_query(issues_query)
    pending, _ = execute_query(pending_query)
    
    total_checks = (cleared[0][0] if cleared and cleared[0][0] > 0 else 0) + (issues[0][0] if issues and issues[0][0] > 0 else 0)
    
    kpis = {
        "candidates_screened": candidates[0][0] if candidates and candidates[0][0] > 0 else 0,
        "cleared_vs_issues": round((cleared[0][0] / total_checks * 100) if total_checks > 0 else 0),
        "average_turnaround": "2.5",  # Placeholder as exact data isn't available
        "pending_clarifications": pending[0][0] if pending and pending[0][0] > 0 else 0,
    }
    return kpis

def get_verification_status_data():
    """Fetches data for the 'Verification Status' bar chart."""
    query = """
    SELECT
        COALESCE(strftime('%Y-%m', order_request_date), 'Unknown') as month,
        COALESCE(order_status, 'Unknown') as order_status,
        COUNT(order_id) as count
    FROM order_request
    GROUP BY month, order_status
    ORDER BY month;
    """
    data, _ = execute_query(query)
    return [{"month": row[0], "order_status": row[1], "count": row[2]} for row in data]

def get_candidate_distribution():
    """Fetches top 3 candidates with their names and cities for the dashboard."""
    query = """
    SELECT subject_name, sbj_city
    FROM subject
    ORDER BY subject_id DESC
    LIMIT 3;
    """
    data, _ = execute_query(query)
    return [{"name": row[0] or 'Unknown', "city": row[1] or 'Unknown'} for row in data]

def get_candidate_locations():
    """Fetches candidate locations for the world map (with hardcoded lat/long for prototype cities)."""
    query = """
    SELECT DISTINCT sbj_city
    FROM subject
    WHERE sbj_city != 'Unknown'
    LIMIT 10;  # Limit for prototype
    """
    data, _ = execute_query(query)
    # Hardcoded approximate lat/long for common cities from data (e.g., Irvine, Montreal)
    city_coords = {
        'Irvine': {'lat': 33.6846, 'lon': -117.8265},
        'Montreal': {'lat': 45.5017, 'lon': -73.5673},
        'New York': {'lat': 40.7128, 'lon': -74.0060},
        'Unknown': {'lat': 0, 'lon': 0}
    }
    locations = []
    for row in data:
        city = row[0]
        coords = city_coords.get(city, {'lat': 0, 'lon': 0})
        locations.append({'city': city, 'lat': coords['lat'], 'lon': coords['lon']})
    return locations

def get_timeframe_data(timeframe: str, metric: str = 'orders'):
    """Generates data for timeframe queries (e.g., last 3 days orders by status)."""
    end_date = datetime.now()
    if timeframe == 'last 1 day':
        start_date = end_date - timedelta(days=1)
    elif timeframe == 'last 3 days':
        start_date = end_date - timedelta(days=3)
    elif timeframe == 'last 10 days':
        start_date = end_date - timedelta(days=10)
    elif timeframe == 'last 1 month':
        start_date = end_date - timedelta(days=30)
    elif timeframe == 'last 1 year':
        start_date = end_date - timedelta(days=365)
    else:
        start_date = end_date - timedelta(days=7)  # Default to week

    query = f"""
    SELECT
        strftime('%Y-%m-%d', order_request_date) as date,
        order_status,
        COUNT(*) as count
    FROM order_request
    WHERE order_request_date >= '{start_date.strftime('%Y-%m-%d')}' AND order_request_date <= '{end_date.strftime('%Y-%m-%d')}'
    GROUP BY date, order_status
    ORDER BY date;
    """
    data, _ = execute_query(query)
    return [{"date": row[0], "status": row[1], "count": row[2]} for row in data]