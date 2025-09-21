import sqlite3
import os
import random
from datetime import datetime, timedelta

def create_database_with_sample_data():
    """
    Generates a new SQLite database with realistic, varied sample data,
    including varied dates and geographic locations for mapping.
    """
    db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'DataSet_Hackathon.db')
    
    # Delete old DB if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # --- Create Tables ---
    # (Using simplified but effective schemas for this generator)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        comp_code TEXT PRIMARY KEY, comp_name TEXT
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS packages (
        package_code INTEGER PRIMARY KEY, package_name TEXT, package_price REAL, comp_code TEXT
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        subject_id INTEGER PRIMARY KEY, subject_name TEXT, sbj_city TEXT, sbj_state TEXT, sbj_country TEXT
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS status_codes (
        status_code TEXT PRIMARY KEY, status_desc TEXT
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_packageId TEXT UNIQUE,
        order_SubjectID INTEGER,
        order_CompanyCode TEXT,
        Order_status TEXT,
        Order_packcageCode INTEGER,
        order_date TEXT
    )""")

    # --- Sample Data ---
    companies = [('TC001', 'TechCorp'), ('DF002', 'DataFlow'), ('CT003', 'CloudNet')]
    packages = [(101, 'Basic', 50.0, 'TC001'), (202, 'Standard', 120.5, 'DF002'), (303, 'Premium', 250.0, 'CT003')]
    status_codes = [('P', 'Pending'), ('F', 'Finished'), ('C', 'Cancelled')]
    
    # locations with country codes for mapping
    locations = [
        ('New York', 'NY', 'USA'), ('Los Angeles', 'CA', 'USA'), ('London', None, 'GBR'),
        ('Tokyo', None, 'JPN'), ('Sydney', None, 'AUS'), ('Chicago', 'IL', 'USA'),
        ('Houston', 'TX', 'USA'), ('Paris', None, 'FRA'), ('Berlin', None, 'DEU'),
        ('Toronto', None, 'CAN'), ('Mumbai', None, 'IND'), ('Sao Paulo', None, 'BRA')
    ]
    
    candidates = []
    for i in range(100):
        first_names = ['John', 'Jane', 'Peter', 'Mary', 'Chris', 'Pat']
        last_names = ['Smith', 'Doe', 'Jones', 'Lee', 'White', 'Green']
        loc = random.choice(locations)
        candidates.append((1000 + i, f"{random.choice(first_names)} {random.choice(last_names)}", loc[0], loc[1], loc[2]))

    orders = []
    for i in range(500):
        candidate = random.choice(candidates)
        company = random.choice(companies)
        package = random.choice(packages)
        status = random.choice(status_codes)
        # Generate dates over the last 2 years to make filtering visible
        order_date = datetime.now() - timedelta(days=random.randint(0, 730))
        orders.append((
            f"Y{random.randint(10000, 99999)}", candidate[0], company[0], 
            status[0], package[0], order_date.strftime('%Y-%m-%d %H:%M:%S')
        ))

    # --- Insert Data ---
    cursor.executemany("INSERT INTO companies VALUES (?, ?)", companies)
    cursor.executemany("INSERT INTO packages VALUES (?, ?, ?, ?)", packages)
    cursor.executemany("INSERT INTO status_codes VALUES (?, ?)", status_codes)
    cursor.executemany("INSERT INTO candidates VALUES (?, ?, ?, ?, ?)", candidates)
    cursor.executemany("INSERT INTO orders (order_packageId, order_SubjectID, order_CompanyCode, Order_status, Order_packcageCode, order_date) VALUES (?, ?, ?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()
    print("✅ New sample database created successfully with varied dates and locations!")

if __name__ == "__main__":
    create_database_with_sample_data()
