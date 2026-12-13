"""
load_data.py - Week 10: put DATA/raw.csv into the database. Safe to run again.

Run it:  python load_data.py
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import create_user_table

CSV_FILE = Path(__file__).parent / "DATA" / "raw.csv"

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    if CSV_FILE.exists():
        rows = load_csv(conn, CSV_FILE)
        print(f"Loaded {rows} rows into the records table.")
    else:
        print("DATA/raw.csv not found - run fetch_data.py first.")

    conn.close()
