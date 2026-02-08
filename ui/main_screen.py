import tkinter as tk
from tkinter import ttk, messagebox
import config
from services import order_service, alert_service
from datetime import datetime

class MainScreen(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        # Data for new order
        self.current_order_items = []
        self.selected_table = tk.StringVar(value="Bàn 1")
        self.overdue_queue = [] # Queue for sequential alerts
        
        self.init_ui()
        self.refresh_kitchen_view()
        
        # Flag to ensure silent startup
        self.is_first_refresh = True
        self.start_auto_refresh()

    def init_ui(self):
        # 3 Panels: Menu (Left), Order (Center), Kitchen (Right)
        paned_window = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True)

        # --- Left Panel: MENU ---
        # --- Left Panel: MENU ---
        self.frame_menu = tk.LabelFrame(paned_window, text="MENU", width=250)
        paned_window.add(self.frame_menu)
        
        # Load Menu from DB
        self.refresh_menu_buttons()

        # Settings Button
        btn_settings = tk.Button(self.frame_menu, text="⚙ Cài đặt / Thêm món", bg="#eee", command=self.open_settings)
        btn_settings.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        # --- Center Panel: ORDER ---
        frame_order = tk.LabelFrame(paned_window, text="TẠO ORDER", width=300)
        paned_window.add(frame_order)
        
        # REFACTOR PACKING ORDER: Buttons at Bottom, Tree at Top (fill)
        
        # 1. Bottom Section (Confirm, Remind, Time)
        bottom_frame = tk.Frame(frame_order)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
        
        tk.Label(bottom_frame, text="* Double click để sửa/xóa món", font=("Arial", 8, "italic")).pack(side=tk.BOTTOM, pady=5)
        
        btn_confirm = tk.Button(bottom_frame, text="XÁC NHẬN ORDER", bg="green", fg="white", font=("Arial", 12, "bold"), command=self.submit_order)
        btn_confirm.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        btn_remind = tk.Button(bottom_frame, text="HỐI (🔔)", bg="orange", fg="black", font=("Arial", 10, "bold"), command=self.manual_remind)
        btn_remind.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        # Time Input
        frame_time = tk.Frame(bottom_frame)
        frame_time.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        tk.Label(frame_time, text="Thời gian chờ (phút):").pack(side=tk.LEFT)
        self.spin_time = tk.Spinbox(frame_time, from_=1, to=60, width=5)
        self.spin_time.delete(0, "end")
        self.spin_time.insert(0, 5) # Default 5
        self.spin_time.pack(side=tk.RIGHT)
        
        # 2. Top Section (Table Select + List) - Takes remaining space
        top_frame = tk.Frame(frame_order)
        top_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Table Selection
        frame_table = tk.Frame(top_frame)
        frame_table.pack(side=tk.TOP, fill=tk.X, pady=5)
        tk.Label(frame_table, text="Chọn bàn:").pack(side=tk.LEFT)
        tables = [f"Bàn {i}" for i in range(1, 21)]
        combo_table = ttk.Combobox(frame_table, textvariable=self.selected_table, values=tables, state="readonly")
        combo_table.pack(side=tk.LEFT, padx=5)
        
        # Order Items List
        self.tree_order = ttk.Treeview(top_frame, columns=("name", "qty", "note"), show="headings")
        self.tree_order.heading("name", text="Món")
        self.tree_order.heading("qty", text="SL")
        self.tree_order.heading("note", text="Ghi chú")
        self.tree_order.column("name", width=120)
        self.tree_order.column("qty", width=30)
        self.tree_order.column("note", width=100)
        self.tree_order.pack(fill=tk.BOTH, expand=True) # expand=True crucial here
        
        # Bind double click explicitly to EDIT
        self.tree_order.bind("<Double-1>", self.edit_item_note)
        
        tk.Label(frame_order, text="* Double click để xóa món", font=("Arial", 8, "italic")).pack(pady=5)

        # --- Right Panel: KITCHEN ---
        frame_kitchen = tk.LabelFrame(paned_window, text="BẾP / PHA CHẾ")
        paned_window.add(frame_kitchen, minsize=400)
        
        # Scrollbar setup for Right Panel
        self.canvas_kitchen = tk.Canvas(frame_kitchen)
        self.scrollbar_kitchen = ttk.Scrollbar(frame_kitchen, orient="vertical", command=self.canvas_kitchen.yview)
        self.scrollable_right_frame = tk.Frame(self.canvas_kitchen)
        
        self.scrollable_right_frame.bind(
            "<Configure>",
            lambda e: self.canvas_kitchen.configure(
                scrollregion=self.canvas_kitchen.bbox("all")
            )
        )
        
        self.canvas_kitchen.create_window((0, 0), window=self.scrollable_right_frame, anchor="nw")
        self.canvas_kitchen.configure(yscrollcommand=self.scrollbar_kitchen.set)
        
        self.canvas_kitchen.pack(side="left", fill="both", expand=True)
        self.scrollbar_kitchen.pack(side="right", fill="y")
        
        # Enable Mouse Wheel Scrolling
        def _on_mousewheel(event):
            self.canvas_kitchen.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas_kitchen.bind_all("<MouseWheel>", _on_mousewheel)

        self.selected_detail_order = None # Track selected order for detail view

        # Split Right Panel into 3 Rows
        # Row 1: Table Overview (30%)
        # Row 2: Order Detail (50%)
        # Row 3: Revenue (20%)
        
        # Row 1: Overview
        self.frame_kitchen_overview = tk.LabelFrame(self.scrollable_right_frame, text="TỔNG QUAN BÀN")
        self.frame_kitchen_overview.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Row 2: Detail
        self.frame_kitchen_detail = tk.LabelFrame(self.scrollable_right_frame, text="CHI TIẾT MÓN")
        self.frame_kitchen_detail.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Row 3: Revenue
        self.frame_kitchen_revenue = tk.LabelFrame(self.scrollable_right_frame, text="DOANH THU")
        self.frame_kitchen_revenue.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5, ipady=5)
        
        # Revenue Labels
        self.lbl_rev_day = tk.Label(self.frame_kitchen_revenue, text="Ngày: 0đ", font=("Arial", 12, "bold"), fg="blue")
        self.lbl_rev_day.pack(side=tk.LEFT, padx=20)
        self.lbl_rev_month = tk.Label(self.frame_kitchen_revenue, text="Tháng: 0đ", font=("Arial", 12, "bold"), fg="green")
        self.lbl_rev_month.pack(side=tk.RIGHT, padx=20)
        
        # Ensure scrollable frame allows full expansion
        # We need to make sure the scrollable_right_frame has a width that matches canvas
        def _configure_window(event):
             self.canvas_kitchen.itemconfig(self.canvas_kitchen.create_window((0,0), window=self.scrollable_right_frame, anchor="nw"), width=event.width)
        self.canvas_kitchen.bind("<Configure>", _configure_window)

    def add_to_order(self, product_name):
        # Check if already exists
        found = False
        for item in self.current_order_items:
            if item['name'] == product_name:
                item['quantity'] += 1
                found = True
                break
        
        if not found:
            self.current_order_items.append({'name': product_name, 'quantity': 1, 'note': ''})
            
        self.refresh_order_tree()

    def refresh_menu_buttons(self):
        # Clear existing buttons (except settings if it's there? No, easier to repack everything)
        for widget in self.frame_menu.winfo_children():
            if widget.cget('text') != "⚙ Cài đặt / Thêm món": # Keep settings button if possible, but simpler to just clear all if we repack settings at bottom or top
                widget.destroy()
        
        # Re-add Settings at Bottom (if mistakenly destroyed) or Top
        # Actually better to separate container.
        # Let's simple clear ALL and rebuild.
        for widget in self.frame_menu.winfo_children():
            widget.destroy()
            
        # Settings Button (At Top for visibility? Or Bottom?)
        btn_settings = tk.Button(self.frame_menu, text="⚙ QUẢN LÝ MENU", bg="gray", fg="white", command=self.open_settings)
        btn_settings.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        # Scrollable Menu? For now just list.
        menu_items = order_service.get_menu() # Returns [{'name':..., 'price':..., 'wait_time':...}]
        
        for item in menu_items:
            display_text = f"{item['name']}\n{item['price']:,}đ"
            btn = tk.Button(self.frame_menu, text=display_text, command=lambda i=item['name']: self.add_to_order(i), height=2)
            btn.pack(fill=tk.X, padx=5, pady=2)

    def open_settings(self):
        root = tk.Toplevel(self)
        root.title("Quản lý Menu")
        root.geometry("400x500")
        
        tk.Label(root, text="THÊM / SỬA MÓN", font=("Arial", 12, "bold")).pack(pady=10)
        
        frame_form = tk.Frame(root)
        frame_form.pack(padx=20, pady=10, fill=tk.X)
        
        tk.Label(frame_form, text="Tên món:").grid(row=0, column=0, sticky="w")
        entry_name = tk.Entry(frame_form)
        entry_name.grid(row=0, column=1, sticky="ew", pady=2)
        
        tk.Label(frame_form, text="Giá:").grid(row=1, column=0, sticky="w")
        entry_price = tk.Entry(frame_form)
        entry_price.grid(row=1, column=1, sticky="ew", pady=2)
        
        # Removed Time Input per user request
        
        # Grid column configure to ensure stretch
        frame_form.grid_columnconfigure(1, weight=1)
        
        def save_product():
            name = entry_name.get()
            price = entry_price.get()
            
            if not name or not price:
                messagebox.showerror("Error", "Vui lòng điền đủ thông tin")
                return
                
            try:
                # wait_time default 0/ignore
                order_service.add_product(name, int(price), 0)
                messagebox.showinfo("Success", "Đã lưu món!")
                self.refresh_menu_buttons()
                root.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Lỗi: {e}")
                
        btn_save = tk.Button(root, text="LƯU MÓN", bg="blue", fg="white", command=save_product)
        btn_save.pack(pady=10, fill=tk.X, padx=20)
        
        # List current? Maybe too complex for now. Just focus on Add/Edit.
        tk.Label(root, text="* Nhập tên món cũ để cập nhật giá/thời gian.", font=("Arial", 9, "italic")).pack()

    def edit_item_note(self, event):
        selected_item = self.tree_order.selection()
        if not selected_item:
            return
            
        item_id = selected_item[0]
        item_index = self.tree_order.index(item_id)
        item_data = self.current_order_items[item_index]
        
        # Create Edit Dialog
        dialog = tk.Toplevel(self)
        dialog.title(f"Sửa món: {item_data['name']}")
        dialog.geometry("300x250")
        
        tk.Label(dialog, text="Số lượng:").pack(pady=5)
        spin_qty = tk.Spinbox(dialog, from_=1, to=100, width=5)
        spin_qty.delete(0, "end")
        spin_qty.insert(0, item_data['quantity'])
        spin_qty.pack()
        
        tk.Label(dialog, text="Ghi chú:").pack(pady=5)
        entry_note = tk.Entry(dialog, width=30)
        entry_note.insert(0, item_data.get('note', ''))
        entry_note.pack(pady=5)
        
        def save():
            new_qty = int(spin_qty.get())
            new_note = entry_note.get()
            
            self.current_order_items[item_index]['quantity'] = new_qty
            self.current_order_items[item_index]['note'] = new_note
            self.refresh_order_tree()
            dialog.destroy()
            
        def remove():
            del self.current_order_items[item_index]
            self.refresh_order_tree()
            dialog.destroy()
            
        frame_btns = tk.Frame(dialog)
        frame_btns.pack(fill=tk.X, pady=20)
        
        tk.Button(frame_btns, text="LƯU", bg="blue", fg="white", command=save).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        tk.Button(frame_btns, text="XÓA MÓN", bg="red", fg="white", command=remove).pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=5)

    def refresh_order_tree(self):
        for i in self.tree_order.get_children():
            self.tree_order.delete(i)
        for item in self.current_order_items:
            note = item.get('note', '')
            self.tree_order.insert("", "end", values=(item['name'], item['quantity'], note))

    def submit_order(self):
        if not self.current_order_items:
            messagebox.showwarning("Cảnh báo", "Chưa chọn món nào!")
            return
            
        try:
            wait_time = int(self.spin_time.get())
            order_service.create_order(self.selected_table.get(), self.current_order_items, wait_time)
            alert_service.play_new_order_sound()
            
            # Clear UI
            self.current_order_items = []
            self.refresh_order_tree()
            self.refresh_kitchen_view()
            
            # Auto-select next table (Smart)
            try:
                current_str = self.selected_table.get()
                current_num = int(current_str.split(' ')[1])
                
                # Get occupied tables
                occupied_tables = order_service.get_occupied_tables()
                # associated numbers
                occupied_nums = []
                for t in occupied_tables:
                    try:
                         occupied_nums.append(int(t.split(' ')[1]))
                    except:
                        pass
                
                next_num = current_num
                found_free = False
                
                # Loop through potential next tables (max 20 tries)
                for _ in range(20):
                    next_num = (next_num % 20) + 1 # 1..20 wrap
                    if next_num not in occupied_nums:
                        found_free = True
                        break
                
                # If found free table, set it. If all full, it will default to next_num from loop (which is current+1 eventually or self)
                # But logical fallback: if all full, just stay or go to next.
                # User said: "if all full... next table" (implied standard wrap). 
                # But "nếu có đơn thì tự động nâng lên bàn 1 ( nếu trống ) ko thì bàn nào trống tự động chọn bàn đó"
                # My logic above searches for the first empty one starting from current+1. 
                # If all are full, `found_free` is False, `next_num` would be back to `current_num` + 1 (looped fully).
                
                self.selected_table.set(f"Bàn {next_num}")
                
            except Exception as e:
                print(f"Auto-next error: {e}")
                pass # Fail silently if format unexpected
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo order: {e}")

    def manual_remind(self):
        # This button is contextual. Spec says "Nhân viên bấm nút HỐI".
        # But HỐI what? Usually a specific table. 
        # The spec says "B. ORDER (giữa) ... Nút: [HỐI 🔔]".
        # And "Test Hối Nước (Thủ Công)... Nhân viên order bấm nút HỐI".
        # If it's a general button, does it separate by table?
        # "4.1 Thao tác: Nhân viên order bấm nút HỐI -> remind_count +1"
        # Implicitly it must remind the order of the *selected table* or list of active orders?
        # A simple "Hối" button in the Order panel usually implies hối the order for the currently selected table in the dropdown.
        # Let's assume it finds the *latest active order* for the selected table.
        
        table_name = self.selected_table.get()
        # Find active order for this table
        orders = order_service.get_active_orders()
        target_order = None
        for order in orders:
            if order['table_name'] == table_name and order['status'] == config.STATUS_NEW:
                target_order = order
                break
        
        if target_order:
            order_service.remind_order(target_order['id'])
            alert_service.play_remind_sound()
            self.refresh_kitchen_view() # To update color/icon if needed
            # Visual feedback
            # messagebox.showinfo("Thông báo", f"Đã hối {table_name}")
        else:
            messagebox.showinfo("Thông báo", f"Không có order mới nào tại {table_name} để hối.")

    def refresh_kitchen_view(self):
        # 1. Update Revenue
        revenue = order_service.calculate_revenue()
        self.lbl_rev_day.config(text=f"Ngày: {revenue['day']:,}đ")
        self.lbl_rev_month.config(text=f"Tháng: {revenue['month']:,}đ")
        
        # 2. Update Overview Grid (Row 1)
        for widget in self.frame_kitchen_overview.winfo_children():
            widget.destroy()
            
        active_orders = order_service.get_active_orders()
        
        # If no detail selected, maybe select first? Or keep None.
        current_detail_still_active = False
        if self.selected_detail_order:
             for o in active_orders:
                 if o['id'] == self.selected_detail_order['id']:
                     self.selected_detail_order = o # Update data
                     current_detail_still_active = True
                     break
        if not current_detail_still_active:
             self.selected_detail_order = None

        # Display Grid
        # Create a grid of buttons for active orders
        row = 0
        col = 0
        for order in active_orders:
            # Color logic
            created_at = datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S.%f") if '.' in order['created_at'] else datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S")
            elapsed = (datetime.now() - created_at).total_seconds() / 60
            max_wait = order.get('max_wait_time', config.AUTO_REMIND_AFTER_MINUTES)
            
            if elapsed < max_wait:
                bg_color = "#90EE90" # Green
            elif elapsed < (max_wait + 2):
                bg_color = "#FFEB3B" # Yellow
            else:
                bg_color = "#F44336" # Red
                
            btn_text = f"{order['table_name']}\n{created_at.strftime('%H:%M')}"
            btn = tk.Button(self.frame_kitchen_overview, text=btn_text, bg=bg_color, width=10, height=3,
                            command=lambda o=order: self.show_detail(o))
            btn.grid(row=row, column=col, padx=5, pady=5)
            
            col += 1
            if col > 4: # 5 columns
                col = 0
                row += 1

        # 3. Update Detail View (Row 2)
        for widget in self.frame_kitchen_detail.winfo_children():
            widget.destroy()
            
        if self.selected_detail_order:
            self.create_order_card(self.selected_detail_order)
        else:
            tk.Label(self.frame_kitchen_detail, text="Chọn bàn để xem chi tiết", font=("Arial", 12, "italic"), fg="gray").pack(expand=True)

    def show_detail(self, order):
        self.selected_detail_order = order
        self.refresh_kitchen_view() # Refresh to show detail

    def create_order_card(self, order):
        # Create full card inside Detail Frame
        # Similar logic but filling the frame
        
        # Color logic again? Or just white bg for detail?
        # Let's use the status color for header
        created_at = datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S.%f") if '.' in order['created_at'] else datetime.strptime(order['created_at'], "%Y-%m-%d %H:%M:%S")
        elapsed = (datetime.now() - created_at).total_seconds() / 60
        max_wait = order.get('max_wait_time', config.AUTO_REMIND_AFTER_MINUTES)
        
        if elapsed < max_wait:
            bg_color = "#90EE90"
        elif elapsed < (max_wait + 2):
            bg_color = "#FFEB3B"
        else:
            bg_color = "#F44336"
            
        container = tk.Frame(self.frame_kitchen_detail, bg="white", bd=2, relief=tk.SUNKEN)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Header
        header = tk.Frame(container, bg=bg_color, pady=5)
        header.pack(fill=tk.X)
        tk.Label(header, text=f"{order['table_name']} - {created_at.strftime('%H:%M')}", bg=bg_color, font=("Arial", 14, "bold")).pack()
        
        # Wait Time info
        tk.Label(header, text=f"Chờ: {int(elapsed)}p / Limit: {max_wait}p", bg=bg_color).pack()

        # Items Scrollable?
        # Detailed items list
        items_frame = tk.Frame(container, bg="white")
        items_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        items_str = order['items_str']
        # Items Formatting
        # Parse items_str or better iterate items? We passed dict.
        # items_str format: "1x Cafe, 2x Tra"
        for item_str in items_str.split(', '):
             tk.Label(items_frame, text=f"• {item_str}", font=("Arial", 12), bg="white", anchor="w").pack(fill=tk.X)
             
        # Total Price
        tk.Label(container, text=f"TỔNG: {order.get('total_price', 0):,}đ", font=("Arial", 14, "bold"), fg="blue", bg="white").pack(pady=5)
        
        # Finish Button
        btn_finish = tk.Button(container, text="XONG (ĐÃ GIAO)", bg="blue", fg="white", font=("Arial", 12, "bold"), height=2,
                               command=lambda: self.deliver_order(order['id']))
        btn_finish.pack(fill=tk.X, padx=20, pady=10)



    def update_status(self, order_id, new_status):
        order_service.update_order_status(order_id, new_status)
        self.refresh_kitchen_view()

    def deliver_order(self, order_id):
        order_service.mark_order_delivered(order_id)
        self.refresh_kitchen_view()

    def start_auto_refresh(self):
        # Periodic check for auto-reminders and UI refresh
        # Check auto reminders
        # Check auto reminders
        reminded_ids = order_service.check_auto_reminders()
        
        # Fix: Startup Silence
        if self.is_first_refresh:
            self.is_first_refresh = False
            # Do NOT play sound on first refresh/startup
        elif reminded_ids:
            alert_service.play_remind_sound()
            
            # Show Popup Logic
            # Get details for reminded orders
            active_orders = order_service.get_active_orders()
            reminded_orders = [o for o in active_orders if o['id'] in reminded_ids]
            
            if reminded_orders:
                self.show_alert_popup(reminded_orders)
            
        # Refresh UI (to update timers/colors/new orders from other sources if any)
        self.refresh_kitchen_view()
        
        # Repeat every 5 seconds (fast enough for "immediate" feel without killing CPU)
        # Spec says "Chuông tự phát" based on timer. 
        self.master.after(5000, self.start_auto_refresh)

    def show_alert_popup(self, overdue_orders):
        # Add new overdue orders to the queue
        # Sort by wait time (Longest wait first = Created earliest)
        overdue_orders.sort(key=lambda x: x['created_at'])
        
        # We replace the queue? Or append?
        # User said: "khi xong cái thông báo đầu tiên sẽ hiển thị luôn thông báo thứ 2"
        # It's safest to just set the queue to the current snapshot if queue is empty.
        # If queue is NOT empty (popup open), we could append uniquely?
        # Simpler: If popup exists, ignore NEW triggers (they will be caught next cycle if still overdue).
        # We only start the chain if no chain is running.
        
        if hasattr(self, 'popup_alert') and self.popup_alert.winfo_exists():
            # Already showing alerts. 
            # Could update queue? No, let user finish current batch. 
            # Next cycle (5s) will catch remaining ones.
            return

        self.overdue_queue = overdue_orders
        self.process_alert_queue()

    def process_alert_queue(self):
        if not self.overdue_queue:
            if hasattr(self, 'popup_alert') and self.popup_alert.winfo_exists():
                self.popup_alert.destroy()
            return
            
        top_order = self.overdue_queue[0]
        
        # Create or Update Popup
        self.display_alert_for_order(top_order)

    def display_alert_for_order(self, order):
        # Helper to create/update popup content
        if hasattr(self, 'popup_alert') and self.popup_alert.winfo_exists():
            popup = self.popup_alert
            # Clear content to redraw? or just Lift?
            # Better to destroy and recreate to ensure clean state or clear children
            for widget in popup.winfo_children():
                widget.destroy()
        else:
            popup = tk.Toplevel(self)
            self.popup_alert = popup
            popup.title("⚠ QUÁ GIỜ!!!")
            popup.geometry("600x400")
            popup.configure(bg="#F44336") # Red background
            
        # Ensure it's on top
        popup.lift()
            
        # Center Content
        frame = tk.Frame(popup, bg="white", padx=20, pady=20)
        frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        tk.Label(frame, text="⚠ CẢNH BÁO QUÁ GIỜ ⚠", fg="red", font=("Arial", 16, "bold"), bg="white").pack(pady=10)
        
        tk.Label(frame, text=f"{order['table_name']}", font=("Arial", 30, "bold"), bg="white", fg="red").pack()
        
        items_text = order['items_str'].replace(', ', '\n')
        tk.Label(frame, text=items_text, font=("Arial", 14), bg="white", justify=tk.LEFT).pack(pady=10)
        
        tk.Label(frame, text=f"TỔNG TIỀN: {order.get('total_price', 0):,}đ", font=("Arial", 20, "bold"), bg="white", fg="blue").pack(pady=10)
        
        def finish_current_and_next():
            self.deliver_order(order['id'])
            # Remove from queue
            if self.overdue_queue:
                self.overdue_queue.pop(0)
            self.process_alert_queue()
            
        def close_and_next():
            # Just remove from queue view (snooze)
            if self.overdue_queue:
                self.overdue_queue.pop(0)
            self.process_alert_queue()
            
        tk.Button(frame, text="XONG (ĐÃ GIAO)", bg="blue", fg="white", font=("Arial", 14, "bold"), command=finish_current_and_next).pack(fill=tk.X, pady=10)
        
        tk.Button(frame, text="ĐÓNG (Sẽ báo lại)", command=close_and_next).pack()
