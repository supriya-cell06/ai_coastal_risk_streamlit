import os
import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coastal_risk.db")

SEED_LOCATIONS = [
    # Karnataka
    ("Mangaluru Coast", "Karnataka", 12.9141, 74.8560, 4.2, 0.8, 3450, 3.8, 2.9, 4100, 8, "High Risk", 88.5),
    ("Udupi - Malpe Beach", "Karnataka", 13.3524, 74.7031, 6.5, 1.4, 3600, 3.4, 2.3, 2100, 6, "Medium Risk", 74.2),
    ("Karwar Coastline", "Karnataka", 14.8136, 74.1297, 11.0, 2.5, 3100, 2.6, 1.1, 1300, 3, "Low Risk", 81.0),
    # Kerala
    ("Kochi - Fort Kochi", "Kerala", 9.9658, 76.2421, 2.4, 0.5, 3150, 4.5, 3.7, 7200, 11, "High Risk", 94.0),
    ("Alappuzha Backwaters", "Kerala", 9.4981, 76.3388, 1.8, 0.7, 2980, 4.3, 3.4, 3800, 10, "High Risk", 91.5),
    ("Kozhikode Beach", "Kerala", 11.2588, 75.7804, 5.8, 1.3, 3250, 3.3, 2.2, 4600, 6, "Medium Risk", 72.8),
    # Tamil Nadu
    ("Chennai - Marina Coast", "Tamil Nadu", 13.0500, 80.2824, 3.1, 0.6, 1450, 4.6, 3.5, 10500, 12, "High Risk", 93.2),
    ("Nagapattinam Coast", "Tamil Nadu", 10.7672, 79.8449, 2.2, 0.9, 1380, 4.8, 4.1, 2900, 11, "High Risk", 95.1),
    ("Kanyakumari Cape", "Tamil Nadu", 8.0883, 77.5385, 14.5, 3.0, 1100, 2.1, 0.9, 1800, 2, "Low Risk", 86.4),
    # Goa
    ("Panaji - Miramar", "Goa", 15.4820, 73.8075, 4.8, 0.9, 2950, 3.6, 2.4, 3400, 7, "Medium Risk", 76.5),
    ("Vasco da Gama Harbour", "Goa", 15.3982, 73.8113, 8.2, 1.8, 2800, 2.9, 1.5, 2900, 4, "Medium Risk", 68.0),
    ("Palolem South Goa", "Goa", 15.0100, 74.0232, 12.4, 2.8, 2700, 2.2, 0.8, 950, 2, "Low Risk", 84.3),
    # Maharashtra
    ("Mumbai - Colaba & Worli", "Maharashtra", 18.9067, 72.8147, 2.8, 0.4, 2450, 4.9, 3.6, 11800, 13, "High Risk", 96.4),
    ("Ratnagiri Coast", "Maharashtra", 16.9902, 73.3120, 9.5, 2.0, 3300, 2.8, 1.6, 1600, 5, "Medium Risk", 71.0),
    ("Alibaug Shoreline", "Maharashtra", 18.6414, 72.8722, 5.0, 1.1, 2250, 3.7, 2.6, 2400, 7, "Medium Risk", 77.9),
    # Andhra Pradesh
    ("Visakhapatnam Coast", "Andhra Pradesh", 17.6868, 83.2185, 6.2, 1.0, 1150, 3.9, 3.1, 5600, 8, "High Risk", 84.7),
    ("Kakinada Bay", "Andhra Pradesh", 16.9891, 82.2475, 2.5, 0.8, 1200, 4.4, 3.9, 3900, 10, "High Risk", 91.0),
    ("Machilipatnam Coast", "Andhra Pradesh", 16.1875, 81.1389, 3.0, 1.2, 1120, 4.1, 3.2, 2600, 9, "High Risk", 87.3),
]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS coastal_locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            state TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            coastal_elevation REAL NOT NULL,
            distance_from_coastline REAL NOT NULL,
            rainfall_intensity REAL NOT NULL,
            sea_level_rise REAL NOT NULL,
            coastal_erosion_rate REAL NOT NULL,
            population_density REAL NOT NULL,
            historical_flood_frequency INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            risk_probability REAL NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_name TEXT NOT NULL,
            state TEXT NOT NULL,
            coastal_elevation REAL,
            distance_from_coastline REAL,
            rainfall_intensity REAL,
            sea_level_rise REAL,
            coastal_erosion_rate REAL,
            population_density REAL,
            historical_flood_frequency INTEGER,
            predicted_risk TEXT NOT NULL,
            risk_probability REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("SELECT COUNT(*) FROM coastal_locations")
    if cur.fetchone()[0] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        for loc in SEED_LOCATIONS:
            cur.execute("""
                INSERT INTO coastal_locations (
                    name, state, latitude, longitude, coastal_elevation,
                    distance_from_coastline, rainfall_intensity, sea_level_rise,
                    coastal_erosion_rate, population_density, historical_flood_frequency,
                    risk_level, risk_probability, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (*loc, now))
    conn.commit()
    conn.close()


def get_all_locations():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM coastal_locations ORDER BY state, name", conn)
    conn.close()
    return df


def add_location(data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO coastal_locations (
            name, state, latitude, longitude, coastal_elevation,
            distance_from_coastline, rainfall_intensity, sea_level_rise,
            coastal_erosion_rate, population_density, historical_flood_frequency,
            risk_level, risk_probability, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"], data["state"], data["latitude"], data["longitude"],
        data["coastal_elevation"], data["distance_from_coastline"],
        data["rainfall_intensity"], data["sea_level_rise"],
        data["coastal_erosion_rate"], data["population_density"],
        data["historical_flood_frequency"], data["risk_level"],
        data["risk_probability"], datetime.now().strftime("%Y-%m-%d %H:%M")
    ))
    conn.commit()
    conn.close()


def delete_location(loc_id):
    conn = get_connection()
    conn.execute("DELETE FROM coastal_locations WHERE id = ?", (loc_id,))
    conn.commit()
    conn.close()
    def log_prediction(location_name, state, params, risk_level, risk_probability, username="user"):
    conn = get_connection()
    conn.execute("""
        INSERT INTO prediction_history (
            username, location_name, state, coastal_elevation, distance_from_coastline,
            rainfall_intensity, sea_level_rise, coastal_erosion_rate,
            population_density, historical_flood_frequency,
            predicted_risk, risk_probability, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        username, location_name, state,
        params["coastal_elevation"], params["distance_from_coastline"],
        params["rainfall_intensity"], params["sea_level_rise"],
        params["coastal_erosion_rate"], params["population_density"],
        params["historical_flood_frequency"], risk_level, risk_probability,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()


def get_prediction_history(limit=50, username=None):
    conn = get_connection()
    if username:
        df = pd.read_sql_query(
            "SELECT * FROM prediction_history WHERE username = ? ORDER BY id DESC LIMIT ?",
            conn, params=(username, int(limit))
        )
    else:
        df = pd.read_sql_query(
            "SELECT * FROM prediction_history ORDER BY id DESC LIMIT ?",
            conn, params=(int(limit),)
        )
    conn.close()
    return df


def log_report(username, location_name, state, risk_level, risk_probability):
    conn = get_connection()
    conn.execute("""
        INSERT INTO report_history (
            username, location_name, state, risk_level, risk_probability, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        username, location_name, state, risk_level, risk_probability,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()


def get_user_reports(username, limit=50):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT created_at, location_name, state, risk_level, risk_probability "
        "FROM report_history WHERE username = ? ORDER BY id DESC LIMIT ?",
        conn, params=(username, int(limit))
    )
    conn.close()
    return df



    
