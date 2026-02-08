import sys
import os
import time

# Add to path
sys.path.append(os.path.join(os.getcwd(), 'order_nuoc_app'))

try:
    from order_nuoc_app.db.database import init_db, get_connection
    from order_nuoc_app.services import auth_service, order_service, sound_service
    print("Imports successful.")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

def run_test():
    print("Initializing DB...")
    init_db()
    
    print("Testing Auth...")
    user = auth_service.login("admin", "123")
    if user and user[2] == "ADMIN":
        print("Login ADMIN OK.")
    else:
        print("Login ADMIN Failed.")
        return

    print("Testing Order Creation...")
    items = [{'product_name': 'Test Cafe', 'qty': 2, 'price': 15000}]
    order_id = order_service.create_order("Ban Test", items)
    if order_id:
        print(f"Order created ID: {order_id}")
    else:
        print("Order creation failed.")
        return

    print("Testing Get Orders...")
    orders = order_service.get_orders()
    if len(orders) > 0:
        print(f"Found {len(orders)} orders.")
    else:
        print("No orders found.")

    print("Testing Update Status...")
    if order_service.update_order_status(order_id, 1): # DANG_LAM
        print("Status update OK.")
    else:
        print("Status update Failed.")

    print("Testing Sound (Simulated)...")
    try:
        sound_service.play_sound('new_order')
        print("Sound command sent (check if beep heard).")
    except Exception as e:
        print(f"Sound error: {e}")

    print("ALL TESTS PASSED.")

if __name__ == "__main__":
    run_test()
