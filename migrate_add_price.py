import sqlite3
import config

def migrate_price():
    print(f"Migrating DB at {config.DB_PATH} to add 'price' column...")
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()

    try:
        # Add price column if not exists
        cursor.execute("ALTER TABLE products ADD COLUMN price INTEGER DEFAULT 0")
        print("Added column: price")
    except Exception as e:
        if "duplicate column name" in str(e).lower():
            print("Column 'price' already exists.")
        else:
            print(f"Error adding column: {e}")

    # Set default prices for existing items (optional, but good for UI)
    defaults = {
        "Cà phê đen": 15000,
        "Cà phê sữa": 18000,
        "Bạc xỉu": 20000,
        "Trà đá": 5000,
        "Trà đào": 25000,
        "Trà vải": 25000,
        "Nước cam": 30000,
        "Sinh tố bơ": 35000,
        "Sting": 12000,
        "Coca": 12000
    }
    
    for name, price in defaults.items():
        cursor.execute("UPDATE products SET price = ? WHERE name = ?", (price, name))
        
    conn.commit()
    conn.close()
    print("Price migration complete.")

if __name__ == "__main__":
    migrate_price()
