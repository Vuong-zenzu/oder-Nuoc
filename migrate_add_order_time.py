import sqlite3
import config

def migrate_order_time():
    print(f"Migrating DB at {config.DB_PATH} to add 'expected_wait_time' column...")
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()

    try:
        # Add expected_wait_time column if not exists
        cursor.execute("ALTER TABLE orders ADD COLUMN expected_wait_time INTEGER DEFAULT 5")
        print("Added column: expected_wait_time")
    except Exception as e:
        if "duplicate column name" in str(e).lower():
            print("Column 'expected_wait_time' already exists.")
        else:
            print(f"Error adding column: {e}")
            
    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate_order_time()
