import sqlite3
import config

print(f"Repairing DB at {config.DB_PATH}...")
conn = sqlite3.connect(config.DB_PATH)
cursor = conn.cursor()

# 1. Ensure table exists (in case it didn't)
# (init_db would do this, but let's be sure)
# schema.sql handles this.

# 2. Add columns if missing
cols_to_add = [
    ('table_name', 'TEXT DEFAULT "Unassigned"'),
    ('status', 'TEXT DEFAULT "new"'),
    ('last_alert', 'DATETIME'),
    ('remind_count', 'INTEGER DEFAULT 0')
]

for col, dtype in cols_to_add:
    try:
        cursor.execute(f"ALTER TABLE orders ADD COLUMN {col} {dtype}")
        print(f"Added column: {col}")
    except Exception as e:
        print(f"Column {col} likely exists or error: {e}")

conn.commit()
conn.close()
print("DB Repair complete.")
