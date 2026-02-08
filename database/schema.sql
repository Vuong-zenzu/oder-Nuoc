-- Add products table
CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  wait_time INTEGER NOT NULL, -- minutes
  price INTEGER DEFAULT 0
);

-- Add added_at to order_items if not exists
-- SQLite ALTER TABLE limitation: can't add column if exists easily in script without check.
-- We will handle this in repair/migration script or assumes fresh start if we delete DB.
-- For now, let's assume we use a migration script for existing DB or just add it.
-- But standard schema for new DB:
CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  table_name TEXT NOT NULL,
  status TEXT NOT NULL, -- new | doing | done
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  last_alert DATETIME,
  remind_count INTEGER DEFAULT 0,
  expected_wait_time INTEGER DEFAULT 5 -- minutes
);

CREATE TABLE IF NOT EXISTS order_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  order_id INTEGER NOT NULL,
  product_name TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders (id)
);
