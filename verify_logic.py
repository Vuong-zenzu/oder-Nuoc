import sqlite3
import config
from services import order_service
from datetime import datetime, timedelta
import os

# Setup test DB
config.DB_PATH = 'test_logic.db'
if os.path.exists(config.DB_PATH):
    os.remove(config.DB_PATH)

import database.db as db
db.init_db()

def verification_log(msg):
    print(f"[VERIFY] {msg}")

try:
    # 1. Test Auto Remind Logic
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    
    now = datetime.now()
    
    # Case A: New Order, created 1 min ago, Wait=5 (Should NOT remind)
    t1 = now - timedelta(minutes=1)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 1", config.STATUS_NEW, t1, t1, 0, 5))
    id_1 = cursor.lastrowid
    
    # Case B: New Order, created 5 mins ago, Wait=5 (Should Remind)
    t5 = now - timedelta(minutes=5)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 2", config.STATUS_NEW, t5, t5, 0, 5))
    id_2 = cursor.lastrowid
    
    # Case C: Doing Order, created 6 mins ago, Wait=5 (Should Remind)
    t6 = now - timedelta(minutes=6)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 3", config.STATUS_DOING, t6, t6, 0, 5))
    id_3 = cursor.lastrowid
    
    # Case D: New Order, created 10 mins ago, Wait=5, Reminded once 1 min ago (Should NOT remind yet)
    t10 = now - timedelta(minutes=10)
    t_alert_1 = now - timedelta(minutes=1)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 4", config.STATUS_NEW, t10, t_alert_1, 1, 5))
    id_4 = cursor.lastrowid
    
    # Case E: New Order, created 10 mins ago, Wait=5, Reminded once 4 mins ago (Should Remind)
    t_alert_4 = now - timedelta(minutes=4)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 5", config.STATUS_NEW, t10, t_alert_4, 1, 5))
    id_5 = cursor.lastrowid

    # Case F: Custom Short Wait Time (1 min), Created 2 mins ago (Should Remind)
    t2 = now - timedelta(minutes=2)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 6", config.STATUS_NEW, t2, t2, 0, 1))
    id_6 = cursor.lastrowid

    # Case G: Custom Long Wait Time (10 mins), Created 6 mins ago (Should NOT Remind yet)
    cursor.execute("INSERT INTO orders (table_name, status, created_at, last_alert, remind_count, expected_wait_time) VALUES (?, ?, ?, ?, ?, ?)",
                   ("Table 7", config.STATUS_NEW, t6, t6, 0, 10))
    id_7 = cursor.lastrowid

    conn.commit()
    conn.close()
    
    verification_log("Checking auto reminders...")
    reminded = order_service.check_auto_reminders()
    
    verification_log(f"Reminded IDs: {reminded}")
    
    assert id_1 not in reminded, "Case A failed: Reminded < 5 mins"
    assert id_2 in reminded, "Case B failed: Did not remind >= 5 mins"
    assert id_3 in reminded, "Case C failed: Did not remind DOING >= 5 mins"
    assert id_4 not in reminded, "Case D failed: Reminded too soon after last alert"
    assert id_5 in reminded, "Case E failed: Did not remind after interval"
    assert id_6 in reminded, "Case F failed: Did not remind for short custom wait time"
    assert id_7 not in reminded, "Case G failed: Reminded too soon for long custom wait time"
    
    verification_log("Auto Remind Logic: PASSED")
    
except Exception as e:
    verification_log(f"FAILED: {e}")
    exit(1)
finally:
    if os.path.exists(config.DB_PATH):
        try:
            os.remove(config.DB_PATH)
        except:
            pass
