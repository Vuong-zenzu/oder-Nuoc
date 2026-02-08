import sqlite3
from datetime import datetime
from ..db.database import get_connection

def create_order(table_name, items):
    """
    items: list of dict {'name': str, 'qty': int}
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # status defaults to 'new'
        now = datetime.now()
        cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert) VALUES (?, 'new', ?, ?)", (table_name, now, now))
        order_id = cursor.lastrowid
        
        for item in items:
            cursor.execute("""
            INSERT INTO order_items (order_id, product_name, quantity)
            VALUES (?, ?, ?)
            """, (order_id, item['name'], item['qty']))
        
        conn.commit()
        return order_id
    except sqlite3.Error as e:
        print(f"Create order error: {e}")
        return None
    finally:
        conn.close()

def get_orders(statuses=None):
    """
    statuses: list of strings, e.g. ['new', 'doing']
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        if statuses:
            placeholders = ','.join('?' * len(statuses))
            sql = f"SELECT * FROM orders WHERE status IN ({placeholders}) ORDER BY created_at ASC"
            cursor.execute(sql, tuple(statuses))
        else:
            cursor.execute("SELECT * FROM orders ORDER BY created_at ASC")
        
        rows = cursor.fetchall()
        orders = []
        for row in rows:
            order = dict(row)
            cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
            item_rows = cursor.fetchall()
            order['items'] = [dict(ir) for ir in item_rows]
            
            # Parse datetime
            try:
                order['created_dt'] = datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S.%f")
            except ValueError:
                try:
                     order['created_dt'] = datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S")
                except:
                     order['created_dt'] = datetime.now()

            try:
                order['last_alert_dt'] = datetime.strptime(order['last_alert'], "%Y-%m-%d %H:%M:%S.%f")
            except ValueError:
                try:
                    order['last_alert_dt'] = datetime.strptime(order['last_alert'], "%Y-%m-%d %H:%M:%S")
                except:
                    order['last_alert_dt'] = datetime.now()

            orders.append(order)
        return orders
    finally:
        conn.close()

def update_status(order_id, new_status):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        conn.commit()
    finally:
        conn.close()

def update_last_alert(order_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET last_alert = ? WHERE id = ?", (datetime.now(), order_id))
        conn.commit()
    finally:
        conn.close()
