import sqlite3
import os

DATABASE = 'database.sqlite'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    # Enforce foreign key constraints
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        conn = get_db()
        with open('schema.sql', 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        print("Database initialized successfully.")
