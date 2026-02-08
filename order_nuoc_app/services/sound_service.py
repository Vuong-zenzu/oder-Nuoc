import winsound
import threading

# Rule: Chuông hối to hơn chuông thường
# Alert (New Order): Ting (Higher pitch short)
# Remind (Hối): Bíp To (Lower pitch, longer, repeated)

def play_alert():
    """Starts a thread to play alert sound."""
    def _play():
        try:
            # Ting
            winsound.Beep(1200, 300) 
        except: pass
    threading.Thread(target=_play).start()

def play_remind():
    """Starts a thread to play remind sound."""
    def _play():
        try:
            # Bíp To Rõ
            winsound.Beep(800, 1000)
            winsound.Beep(800, 1000)
        except: pass
    threading.Thread(target=_play).start()
