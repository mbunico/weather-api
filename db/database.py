import sqlite3

conn = sqlite3.connect("weather.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS searches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    country TEXT,
    lat REAL,
    lon REAL,
    temp REAL,
    feels_like REAL,
    description TEXT,
    humidity INTEGER,
    pressure INTEGER,
    wind_speed REAL,
    icon TEXT,
    forecast_json TEXT,
    searched_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
