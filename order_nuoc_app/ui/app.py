import tkinter as tk
from tkinter import messagebox
from .login_screen import LoginScreen
from .order_screen import OrderScreen
from .bartender_screen import BartenderScreen
from .admin_screen import AdminScreen

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("App Order Nước Offline")
        self.geometry("1024x768")
        
        # Session state
        self.current_user = None
        
        # Container for pages
        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Pages cache
        self.frames = {}
        
        # Start with Login
        self.show_login()

    def show_login(self):
        self.clear_frames()
        self.current_user = None
        # Destroy existing frames to reset state
        for frame in self.frames.values():
            frame.destroy()
        self.frames = {}
        
        login_frame = LoginScreen(self.container, self)
        self.frames["LoginScreen"] = login_frame
        login_frame.grid(row=0, column=0, sticky="nsew")
        login_frame.tkraise()

    def show_main_screen(self, user):
        self.current_user = user
        role = user[2] # username, password, role
        
        self.clear_frames()
        
        if role == "ADMIN":
            frame = AdminScreen(self.container, self)
        elif role == "ORDER":
            frame = OrderScreen(self.container, self)
        elif role == "PHA_CHE":
            frame = BartenderScreen(self.container, self)
        else:
            messagebox.showerror("Error", f"Unknown role: {role}")
            return

        frame.grid(row=0, column=0, sticky="nsew")
        frame.tkraise()
    
    def clear_frames(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def logout(self):
        if messagebox.askyesno("Logout", "Bạn có chắc muốn đăng xuất?"):
            self.show_login()

if __name__ == "__main__":
    app = App()
    app.mainloop()
