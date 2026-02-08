import os

# Configuration Constants
# DB_PATH = 'app.db' # This line is replaced by the conditional logic below
TIME_BETWEEN_REMINDERS_MINUTES = 0.5 # 30 seconds
AUTO_REMIND_AFTER_MINUTES = 5
MAX_REMIND_COUNT = 3

import sys

# Paths to assets
if getattr(sys, 'frozen', False):
    # Running as compiled exe
    # Base dir for internal assets (bundled)
    BASE_DIR = sys._MEIPASS
    # Dir for external data (Database) - logic: same folder as exe
    EXE_DIR = os.path.dirname(sys.executable)
    DB_PATH = os.path.join(EXE_DIR, 'app.db')
else:
    # Running as script
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, 'app.db')

ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
SOUND_NEW_ORDER = os.path.join(BASE_DIR, 'âm thanh khi oder.mp3')
SOUND_REMIND = os.path.join(BASE_DIR, 'âm thanh thông báo.mp3') # Located in root dload dir based on list_dir
# Wait, list_dir showed it in root: c:\Users\PC\Downloads\odernuoc\âm thanh thông báo.mp3
# config.py is in c:\Users\PC\Downloads\odernuoc\config.py
# BASE_DIR = os.path.dirname(os.path.abspath(__file__)) -> c:\Users\PC\Downloads\odernuoc
# So it is os.path.join(BASE_DIR, 'âm thanh thông báo.mp3')

# SOUND_REMIND = os.path.join(BASE_DIR, 'âm thanh thông báo.mp3') # This line was a duplicate and is removed.

# Status Constants
STATUS_NEW = "new"  # Chua lam
STATUS_DOING = "doing"  # Dang lam
STATUS_DONE = "done"  # Da xong / Da giao
