"""
users.py - Week 9 and 10: register and log in, with users stored in the database.
"""

import sqlite3

import bcrypt


def generate_hash(password):
    """Turn a password into a bcrypt hash (as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def add_user(conn, username, password_hash):
    """INSERT one user. Gives sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()
    cur.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
    conn.commit()


def get_user(conn, username):
    """Find one user: (id, username, password_hash, ...), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def register_user(conn, username, password):
    """Add a new user. Returns (True or False, message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check the username and password. Returns (True or False, message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."   # same message, so nobody learns which part was wrong
