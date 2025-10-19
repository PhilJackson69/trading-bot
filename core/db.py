# core/db.py

import sqlite3
from datetime import datetime
import os

DB_PATH = os.path.join(os.getcwd(), "trade_logs.db")

# Create the database and table if not exists
def initialize_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                direction TEXT NOT NULL,
                price REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.commit()

# Log a trade

def log_trade_db(ticker, direction, price, timestamp):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO trades (ticker, direction, price, timestamp)
            VALUES (?, ?, ?, ?)
        """, (ticker, direction, round(price, 2), timestamp))
        conn.commit()
