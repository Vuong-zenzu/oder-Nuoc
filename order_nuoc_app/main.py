import tkinter as tk
import sys
import os

# Relative imports for module execution
from .db.database import init_db
from .ui.main_screen import MainScreen

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("App Order Nước Offline (Unified)")
        self.geometry("1200x800")
        
        screen = MainScreen(self, self)
        screen.pack(fill="both", expand=True)

    def logout(self):
        pass # No Auth

if __name__ == "__main__":
    init_db()
    app = App()
    app.mainloop()
