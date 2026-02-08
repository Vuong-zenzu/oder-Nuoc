import winsound
import os
import config
import threading
import ctypes
import time

def play_mp3(path):
    """Play MP3 using Windows MCI"""
    try:
        alias = "mp3_sound"
        # Close in case open
        ctypes.windll.winmm.mciSendStringW(f"close {alias}", None, 0, 0)
        
        # Open
        # Need to handle spaces in path by quoting
        cmd_open = f'open "{path}" type mpegvideo alias {alias}'
        ret = ctypes.windll.winmm.mciSendStringW(cmd_open, None, 0, 0)
        if ret != 0:
            print(f"MCI Open Error: {ret}")
            return

        # Play
        ctypes.windll.winmm.mciSendStringW(f"play {alias}", None, 0, 0)
        
        # Limit to 3 seconds per user request
        time.sleep(3)
        ctypes.windll.winmm.mciSendStringW(f"stop {alias}", None, 0, 0)
        ctypes.windll.winmm.mciSendStringW(f"close {alias}", None, 0, 0)
    except Exception as e:
        print(f"MP3 Play Error: {e}")

def play_sound(sound_path):
    """Plays a sound file asynchronously to avoid blocking UI."""
    if os.path.exists(sound_path):
        ext = os.path.splitext(sound_path)[1].lower()
        
        if ext == '.mp3':
            threading.Thread(target=lambda: play_mp3(sound_path), daemon=True).start()
        else:
            # winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            # Using threading to ensure it doesn't block if we use a different method later
            threading.Thread(target=lambda: winsound.PlaySound(sound_path, winsound.SND_FILENAME), daemon=True).start()
    else:
        print(f"Warning: Sound file not found: {sound_path}")

def play_new_order_sound():
    play_sound(config.SOUND_NEW_ORDER)

def play_remind_sound():
    play_sound(config.SOUND_REMIND)
