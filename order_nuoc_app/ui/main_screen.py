import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ..services import order_service, sound_service

class MainScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Grid Layout 1x3
        self.columnconfigure(0, weight=1, uniform="group1") # Menu
        self.columnconfigure(1, weight=1, uniform="group1") # Order
        self.columnconfigure(2, weight=2, uniform="group1") # Kitchen
        self.rowconfigure(0, weight=1)

        # Style
        style = ttk.Style()
        style.configure("Header.TLabel", font=("Arial", 16, "bold"), padding=10)
        
        # --- COL 1: MENU ---
        self.col_menu = tk.Frame(self, bg="#f0f0f0")
        self.col_menu.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        
        tk.Label(self.col_menu, text="THỰC ĐƠN", font=("Arial", 14, "bold"), bg="#2196F3", fg="white").pack(fill="x")
        
        self.menu_items = [
            ("Cà phê đen", 15), ("Cà phê sữa", 18), ("Bạc xỉu", 20),
            ("Trà đá", 5), ("Nước cam", 25), ("Sinh tố bơ", 30),
            ("Trà đào", 25), ("Lipton chanh", 20), ("Sting dâu", 12)
        ]
        
        menu_scroll = tk.Frame(self.col_menu)
        menu_scroll.pack(fill="both", expand=True)
        
        for name, price in self.menu_items:
            btn = tk.Button(menu_scroll, text=f"{name}\n{price}k", font=("Arial", 12), height=3,
                            bg="white", command=lambda n=name: self.add_to_cart(n))
            btn.pack(fill="x", padx=10, pady=5)
            
        # --- COL 2: ORDER CREATION ---
        self.col_order = tk.Frame(self, bg="#e0e0e0")
        self.col_order.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)
        
        tk.Label(self.col_order, text="TẠO ORDER", font=("Arial", 14, "bold"), bg="#4CAF50", fg="white").pack(fill="x")
        
        # Table Select
        tk.Label(self.col_order, text="Chọn Bàn:", font=("Arial", 12)).pack(pady=5)
        self.table_var = tk.StringVar(value="Ban 1")
        tk.OptionMenu(self.col_order, self.table_var, *[f"Ban {i}" for i in range(1, 11)]).pack()
        
        # Cart List
        self.cart_list = tk.Listbox(self.col_order, font=("Arial", 12))
        self.cart_list.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.cart = [] # [{'name': str, 'qty': int}]
        
        tk.Button(self.col_order, text="Xóa món chọn", command=self.remove_from_cart, bg="orange").pack(fill="x", padx=5)
        
        # Confirm Button
        tk.Button(self.col_order, text="XÁC NHẬN ORDER", font=("Arial", 14, "bold"), bg="red", fg="white", height=2,
                  command=self.submit_order).pack(fill="x", padx=5, pady=20)

        # Hối Manual Section (Moved here as per spec "Nút HỐI" in Col 2)
        # But Hối needs a target. Let's list active tables here? 
        # Or just a "Hối Bàn Đang Chọn"?
        tk.Label(self.col_order, text="HỐI THỦ CÔNG", font=("Arial", 12, "bold"), bg="yellow").pack(fill="x", pady=10)
        tk.Label(self.col_order, text="(Chọn bàn ở trên rồi bấm)").pack()
        tk.Button(self.col_order, text="🔔 HỐI NƯỚC", font=("Arial", 12, "bold"), bg="yellow", 
                  command=self.manual_remind).pack(fill="x", padx=5, pady=5)

        # --- COL 3: KITCHEN ---
        self.col_kitchen = tk.Frame(self, bg="#37474F")
        self.col_kitchen.grid(row=0, column=2, sticky="nsew", padx=2, pady=2)
        
        tk.Label(self.col_kitchen, text="BẾP / PHA CHẾ", font=("Arial", 14, "bold"), bg="#FF9800", fg="white").pack(fill="x")
        
        self.kitchen_canvas = tk.Canvas(self.col_kitchen, bg="#37474F")
        k_scroll = tk.Scrollbar(self.col_kitchen, command=self.kitchen_canvas.yview)
        self.kitchen_frame = tk.Frame(self.kitchen_canvas, bg="#37474F")
        
        self.kitchen_frame.bind("<Configure>", lambda e: self.kitchen_canvas.configure(scrollregion=self.kitchen_canvas.bbox("all")))
        self.kitchen_canvas.create_window((0,0), window=self.kitchen_frame, anchor="nw")
        self.kitchen_canvas.configure(yscrollcommand=k_scroll.set)
        
        self.kitchen_canvas.pack(side="left", fill="both", expand=True)
        k_scroll.pack(side="right", fill="y")
        
        # Auto Loop
        self.after_id = None
        self.refresh_loop()

    # --- CART ACTIONS ---
    def add_to_cart(self, name):
        # Check if exists
        found = False
        for item in self.cart:
            if item['name'] == name:
                item['qty'] += 1
                found = True
                break
        if not found:
            self.cart.append({'name': name, 'qty': 1})
        self.update_cart_display()

    def remove_from_cart(self):
        sel = self.cart_list.curselection()
        if not sel: return
        idx = sel[0]
        del self.cart[idx]
        self.update_cart_display()

    def update_cart_display(self):
        self.cart_list.delete(0, tk.END)
        for item in self.cart:
            self.cart_list.insert(tk.END, f"{item['name']} (x{item['qty']})")

    def submit_order(self):
        if not self.cart:
            messagebox.showwarning("Trống", "Chọn món trước!")
            return
        
        table = self.table_var.get()
        order_service.create_order(table, self.cart)
        sound_service.play_alert() # Ting
        
        self.cart = []
        self.update_cart_display()
        self.refresh_kitchen() # Instant update

    # --- KITCHEN LOGIC ---
    def refresh_loop(self):
        try:
            self.refresh_kitchen()
            self.check_auto_alerts()
        except: pass
        self.after_id = self.after(5000, self.refresh_loop)

    def refresh_kitchen(self):
        # Clear
        for w in self.kitchen_frame.winfo_children():
            w.destroy()
            
        orders = order_service.get_orders(statuses=['new', 'doing']) 
        
        # Display logic: 2 columns in Kitchen? Or just stacked. Spec says 2 zones "Order new" "Order doing".
        # Let's stack them visually.
        
        # Zone NEW
        tk.Label(self.kitchen_frame, text=f"--- CHỜ LÀM ({len([o for o in orders if o['status']=='new'])}) ---", 
                 fg="white", bg="#37474F", font=("Arial", 12, "bold")).pack(fill="x", pady=5)
        
        for order in orders:
            if order['status'] == 'new':
                self.create_card(order, "#FFEBEE") # Red tint
                
        # Zone DOING
        tk.Label(self.kitchen_frame, text=f"--- ĐANG LÀM ({len([o for o in orders if o['status']=='doing'])}) ---", 
                 fg="white", bg="#37474F", font=("Arial", 12, "bold")).pack(fill="x", pady=10)
        
        for order in orders:
            if order['status'] == 'doing':
                self.create_card(order, "#FFF9C4") # Yellow tint

    def create_card(self, order, bg_color):
        card = tk.Frame(self.kitchen_frame, bg=bg_color, bd=2, relief="raised")
        card.pack(fill="x", padx=10, pady=5)
        
        # Header: Table + Time
        diff = int((datetime.now() - order['created_dt']).total_seconds() / 60)
        tk.Label(card, text=f"{order['table_name']} - {diff} phút trước", bg=bg_color, font=("Arial", 12, "bold")).pack(anchor="w")
        
        # Items
        items_str = ", ".join([f"{i['product_name']} (x{i['quantity']})" for i in order['items']])
        tk.Label(card, text=items_str, bg=bg_color, wraplength=400, justify="left").pack(anchor="w", pady=2)
        
        # Button
        btn_frame = tk.Frame(card, bg=bg_color)
        btn_frame.pack(fill="x", pady=2)
        
        if order['status'] == 'new':
            tk.Button(btn_frame, text="NHẬN LÀM", bg="#2196F3", fg="white", 
                      command=lambda id=order['id']: self.set_status(id, 'doing')).pack(side="right")
        elif order['status'] == 'doing':
            tk.Button(btn_frame, text="XONG", bg="#4CAF50", fg="white",
                      command=lambda id=order['id']: self.set_status(id, 'done')).pack(side="right")

    def set_status(self, oid, status):
        order_service.update_status(oid, status)
        self.refresh_kitchen()

    # --- ALERTS ---
    def manual_remind(self):
        # Remind all 'new' orders for selected table? 
        table = self.table_var.get()
        orders = order_service.get_orders(statuses=['new'])
        targets = [o for o in orders if o['table_name'] == table]
        
        if not targets:
            messagebox.showinfo("Info", f"Không có đơn mới nào của {table} để hối!")
            return
            
        sound_service.play_remind()
        messagebox.showinfo("Hối", f"Đã hối {len(targets)} đơn của {table}!")
        
        # Update last_alert for them to reset auto-timer
        for o in targets:
            order_service.update_last_alert(o['id'])

    def check_auto_alerts(self):
        # Spec rule: If status=new and (now - last_alert) > X mins -> Sound
        # X default = 3 mins (Spec 7.3 says check 'Created' vs 'Now' > X? Spec 7.3 says "Quá X phút chưa nhận làm -> tự phát chuông".
        # Also "Lặp lại mỗi: 3 phút". So we should check last_alert.
        
        orders = order_service.get_orders(statuses=['new'])
        now = datetime.now()
        
        for o in orders:
            # Check time since LAST alert (if never alerted, use created_at)
            ref_time = o['last_alert_dt']
            diff_sec = (now - ref_time).total_seconds()
            
            # Use 3 minutes = 180s for demo (or spec X=5, repeat=3)
            # Spec 6.2: X=5 default, repeat 3.
            # Simplified for demo: just check every 3 mins from last alert.
            
            if diff_sec > 180: # 3 mins
                 sound_service.play_remind()
                 order_service.update_last_alert(o['id'])
                 print(f"Auto Alert for Order {o['id']}")
