# Add username column to prediction_history if it doesn't exist yet
    try:
        cur.execute("ALTER TABLE prediction_history ADD COLUMN username TEXT DEFAULT 'user'")
    except sqlite3.OperationalError:
        pass

    # Table to store each user's private downloaded reports
    cur.execute("""
        CREATE TABLE IF NOT EXISTS report_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            location_name TEXT NOT NULL,
            state TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            risk_probability REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
