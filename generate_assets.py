import wave
import math
import struct
import os

def generate_beep(filename, duration=0.5, frequency=440.0):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    amplitude = 16000
    
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        
        for i in range(n_samples):
            # Generate sine wave
            sample = int(amplitude * math.sin(2 * math.pi * frequency * i / sample_rate))
            # Pack as 16-bit little-endian
            data = struct.pack('<h', sample)
            wav_file.writeframes(data)

# Ensure directory exists
assets_dir = 'assets'
if not os.path.exists(assets_dir):
    os.makedirs(assets_dir)

# Generate 'alert.wav' (Ting - High pitch, short)
generate_beep(os.path.join(assets_dir, 'alert.wav'), duration=0.3, frequency=880.0)

# Generate 'remind.wav' (Remind - Lower pitch or louder/longer, spec says "To hơn", "Bíp to")
# For "To hơn", we can just use same amplitude (max range) or distinct sound.
# Let's use a two-tone or just lower frequency to distinguish.
generate_beep(os.path.join(assets_dir, 'remind.wav'), duration=0.8, frequency=440.0)

print("Generated audio assets.")
