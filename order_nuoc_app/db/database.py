import sqlite3
import os

DB_NAME = "app.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # orders: status = new | doing | done
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_alert TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # order_items
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_name TEXT,
        quantity INTEGER,
        FOREIGN KEY (order_id) REFERENCES orders (id)
    );
    """)

    conn.commit()
    conn.close()
    print("Database (Unified Schema) initialized.")

if __name__ == "__main__":
    init_db()
