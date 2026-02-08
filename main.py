import tkinter as tk
import database.db as db
from ui.main_screen import MainScreen
import os

def main():
    # Initialize DB
    print("Initializing Database...")
    db.init_db()
    
    # Create Root Window
    root = tk.Tk()
    root.title("App Order Nước Offline")
    root.geometry("1024x600")
    
    # Initialize UI
    app = MainScreen(root)
    
    print("App Started.")
    root.mainloop()

if __name__ == "__main__":
    main()
