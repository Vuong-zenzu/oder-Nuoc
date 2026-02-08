import sqlite3
import config
from datetime import datetime

def repair_and_seed():
    print(f"Migrating DB at {config.DB_PATH}...")
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()

    # 1. Create Prod Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      wait_time INTEGER NOT NULL
    );
    """)

    # 2. Add added_at to order_items
    try:
        cursor.execute("ALTER TABLE order_items ADD COLUMN added_at DATETIME")
        print("Added column: added_at")
    except Exception:
        pass # Likely exists

    # 3. Seed Products
    # Clear existing to ensure clean seed
    cursor.execute("DELETE FROM products")
    
    products = [
        ("Cà phê đen", 5),
        ("Cà phê sữa", 5),
        ("Bạc xỉu", 6),
        ("Trà đá", 2),
        ("Trà đào", 8),
        ("Trà vải", 8),
        ("Nước cam", 10),
        ("Sinh tố bơ", 12),
        ("Sting", 1),
        ("Coca", 1)
    ]
    
    cursor.executemany("INSERT INTO products (name, wait_time) VALUES (?, ?)", products)
    print("Seeded products.")
    
    # 4. Update existing items added_at if NULL
    cursor.execute("UPDATE order_items SET added_at = (SELECT created_at FROM orders WHERE orders.id = order_items.order_id) WHERE added_at IS NULL")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    repair_and_seed()
