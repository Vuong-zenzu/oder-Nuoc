import sqlite3
import config

def migrate():
    print("Migrating: Adding 'note' column to 'order_items' table...")
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        cursor.execute("PRAGMA table_info(order_items)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'note' not in columns:
            cursor.execute("ALTER TABLE order_items ADD COLUMN note TEXT")
            print("Added 'note' column.")
        else:
            print("'note' column already exists.")
            
        conn.commit()
        print("Migration complete.")
    except Exception as e:
        print(f"Migration failed: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
