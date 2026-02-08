import sqlite3
import config
from datetime import datetime

def get_connection():
    return sqlite3.connect(config.DB_PATH)

def get_menu():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name, wait_time, price FROM products")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def add_product(name, price, wait_time):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Check if exists
        cursor.execute("SELECT id FROM products WHERE name = ?", (name,))
        if cursor.fetchone():
            # Update
            cursor.execute("UPDATE products SET price = ?, wait_time = ? WHERE name = ?", (price, wait_time, name))
        else:
            # Insert
            cursor.execute("INSERT INTO products (name, wait_time, price) VALUES (?, ?, ?)", (name, wait_time, price))
        conn.commit()
    finally:
        conn.close()

def create_order(table_name, items, wait_time=5):
    """
    items: list of dicts {'name': str, 'quantity': int}
    wait_time: int (minutes)
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        now = datetime.now()
        cursor.execute(
            "INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, 0, ?)",
            (table_name, config.STATUS_DOING, now, now, wait_time)
        )
        order_id = cursor.lastrowid
        
        for item in items:
            note = item.get('note', '')
            cursor.execute(
                "INSERT INTO order_items (order_id, product_name, quantity, added_at, note) VALUES (?, ?, ?, ?, ?)",
                (order_id, item['name'], item['quantity'], now, note)
            )
        
        conn.commit()
        return order_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_active_orders():
    """
    Returns orders that are NOT delivered.
    Includes item details.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        # Fetch orders
        # config.STATUS_DONE is 'done'. We filter out 'delivered' if we use that status, or just 'DA_GIAO'.
        # Assuming we update status to 'delivered' when "DA_GIAO".
        cursor.execute("SELECT * FROM orders WHERE status != 'delivered' ORDER BY created_at")
        orders = [dict(row) for row in cursor.fetchall()]
        
        # Fetch items for each order
        for order in orders:
            cursor.execute("""
                SELECT i.quantity, i.product_name, p.wait_time, p.price, i.note
                FROM order_items i 
                LEFT JOIN products p ON i.product_name = p.name
                WHERE i.order_id = ?
            """, (order['id'],))
            items = cursor.fetchall()
            
            # Format items string with notes
            item_strs = []
            for i in items:
                # i[0]: qty, i[1]: name, i[2]: wait, i[3]: price, i[4]: note
                base_str = f"{i[0]}x {i[1]}"
                if i[4]: # If note exists
                    base_str += f" ({i[4]})"
                item_strs.append(base_str)
                
            order['items_str'] = ", ".join(item_strs)
            
            # Calculate Total Price
            total_price = 0
            for item in items:
                qty = item[0]
                price = item[3] if item[3] is not None else 0
                total_price += (qty * price)
            
            order['total_price'] = total_price
            
            # Use expected_wait_time from order
            # (We need to select it first, updated query above or just trust it's in * if schema matches)
            # Actually get_active_orders does "SELECT *", so expected_wait_time is in `order` dict if migration ran.
            
            order['max_wait_time'] = order['expected_wait_time']
            
            # Calculate Total Price
            total = 0
            for item in items:
                # item[0]: quantity, item[2]: wait_time, need price.
                # Query above was: SELECT i.quantity, i.product_name, p.wait_time
                # I need to add p.price to query.
                pass
                
        return orders
    finally:
        conn.close()

def update_order_status(order_id, new_status):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        conn.commit()
    finally:
        conn.close()

def mark_order_delivered(order_id):
    update_order_status(order_id, 'delivered')

def remind_order(order_id):
    conn = get_connection()
    try:
        now = datetime.now()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE orders SET last_alert = ?, remind_count = remind_count + 1 WHERE id = ?",
            (now, order_id)
        )
        conn.commit()
    finally:
        conn.close()

def check_auto_reminders():
    """
    Global Logic:
    - If status is NEW or DOING
    - If elapsed time >= 5 minutes (AUTO_REMIND_AFTER_MINUTES)
    - Trigger remind if not already reminded enough times.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    reminded_ids = []
    
    try:
        cursor = conn.cursor()
        # Check active orders (implying NEW or DOING, basically not delivered/done)
        # Actually spec says: time based colors apply. Remind applies usually when it turns Yellow (5 mins).
        # We generally only auto-remind NEW orders or DOING? Spec implies "Quên làm" -> remind.
        # Let's target NEW and DOING.
        cursor.execute("SELECT * FROM orders WHERE status IN (?, ?)", (config.STATUS_NEW, config.STATUS_DOING))
        orders = cursor.fetchall()
        
        now = datetime.now()
        
        for order in orders:
            order_id = order['id']
            created_at_str = order['created_at']
            if '.' in created_at_str:
                created_at = datetime.strptime(created_at_str, "%Y-%m-%d %H:%M:%S.%f")
            else:
                created_at = datetime.strptime(created_at_str, "%Y-%m-%d %H:%M:%S")
                
            elapsed_minutes = (now - created_at).total_seconds() / 60
            
            # Logic: Auto remind when it passes the threshold (5 mins)
            # We need to avoid spamming.
            # Strategy:
            # If elapsed >= 5 mins AND remind_count == 0: Remind!
            # If elapsed >= 5 mins AND remind_count > 0: Remind again every X mins?
            # Config says: TIME_BETWEEN_REMINDERS_MINUTES = 3
            
            should_remind = False
            
            # Use expected_wait_time from order
            dynamic_wait_time = order['expected_wait_time']
            # If NULL (old orders), default to config
            if dynamic_wait_time is None:
                dynamic_wait_time = config.AUTO_REMIND_AFTER_MINUTES
            
            should_remind = False
            
            if elapsed_minutes >= dynamic_wait_time:
                if order['remind_count'] == 0:
                    should_remind = True
                elif order['remind_count'] < config.MAX_REMIND_COUNT:
                    last_alert_str = order['last_alert']
                    if '.' in last_alert_str:
                        last_alert = datetime.strptime(last_alert_str, "%Y-%m-%d %H:%M:%S.%f")
                    else:
                        last_alert = datetime.strptime(last_alert_str, "%Y-%m-%d %H:%M:%S")
                        
                    if (now - last_alert).total_seconds() >= config.TIME_BETWEEN_REMINDERS_MINUTES * 60:
                        should_remind = True
            
            if should_remind:
                # Trigger Remind
                cursor.execute(
                    "UPDATE orders SET last_alert = ?, remind_count = remind_count + 1 WHERE id = ?",
                    (now, order_id)
                )
                reminded_ids.append(order_id)
        
        conn.commit()
    except Exception as e:
        print(f"Error checking reminders: {e}")
    finally:
        conn.close()
        
    return reminded_ids

def get_occupied_tables():
    """Returns a list of table names that have active orders (new/doing)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT table_name FROM orders WHERE status IN (?, ?)", (config.STATUS_NEW, config.STATUS_DOING))
        return [row[0] for row in cursor.fetchall()]
    finally:
        conn.close()

def calculate_revenue():
    """
    Returns {'day': int, 'month': int}
    Calculates revenue from 'delivered' orders.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        now = datetime.now()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Calculate Daily
        # Join orders -> order_items -> products (price)
        # Assuming product price at time of order is what matters, but we only have current product price unless we snapshotted it.
        # Implementation plan assumed joining products.
        # Wait, get_active_orders calculates total_price on fly. delivered orders are in DB.
        # We need to sum (quantity * product_price) for delivered orders.
        # Ideally we stored price in order_items but we didn't. We use current product price.
        
        query = """
            SELECT SUM(i.quantity * p.price)
            FROM orders o
            JOIN order_items i ON o.id = i.order_id
            JOIN products p ON i.product_name = p.name
            WHERE o.status = 'delivered' AND o.created_at >= ?
        """
        
        cursor.execute(query, (start_of_day,))
        day_rev = cursor.fetchone()[0] or 0
        
        cursor.execute(query, (start_of_month,))
        month_rev = cursor.fetchone()[0] or 0
        
        return {'day': day_rev, 'month': month_rev}
    finally:
        conn.close()
