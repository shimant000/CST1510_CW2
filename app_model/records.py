"""
records.py - Week 10: the repo data in the 'records' table.

Each row is found by its row_id (SQLite's built-in rowid).
"""

import pandas as pd

COLUMNS = ["name", "language", "stars", "forks", "open_issues", "created"]


def load_csv(conn, csv_path):
    """Copy the CSV into the records table (replacing the old data). Returns the number of rows."""
    df = pd.read_csv(csv_path)
    df.to_sql("records", conn, if_exists="replace", index=False)
    return len(df)


def get_all_records(conn):
    """Every row as a table, with a row_id column at the front."""
    return pd.read_sql("SELECT rowid AS row_id, * FROM records", conn)


def count_records(conn):
    """How many rows there are."""
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM records")
    return cur.fetchone()[0]


def check_column(column):
    """A ? can't be used for a column name, so only the real column names are allowed."""
    if column not in COLUMNS:
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text):
    """Rows where the column contains the text."""
    check_column(column)
    sql = f"SELECT rowid AS row_id, * FROM records WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, name, language, stars, forks, open_issues, created):
    """INSERT one new repo."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO records (name, language, stars, forks, open_issues, created) VALUES (?, ?, ?, ?, ?, ?)",
        (name, language, stars, forks, open_issues, created),
    )
    conn.commit()


def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 = no such row)."""
    check_column(column)
    cur = conn.cursor()
    cur.execute(f"UPDATE records SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute("DELETE FROM records WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount
