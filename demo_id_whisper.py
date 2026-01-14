#!/usr/bin/env python3
"""
Indonesian Speech Recognition Demo using Faster-Whisper
Works better for Indonesian than Vosk!
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from faster_whisper import WhisperModel
from audio_capture import AudioCapture
from display import TranscriptionDisplay
import numpy as np

print("\n" + "=" * 60)
print("  PENGENALAN SUARA BAHASA INDONESIA")
print("  Indonesian Speech Recognition (Faster-Whisper)")
print("=" * 60 + "\n")

print("Downloading and loading Indonesian model...")
print("(First time may take a few minutes to download)")
print("-" * 60)

# Initialize Whisper model (tiny is fast, good for testing)
model = WhisperModel("tiny", device="cpu", compute_type="int8")

print("✓ Model loaded\n")

# Initialize components
display = TranscriptionDisplay()
audio_capture = AudioCapture()

# List audio devices
print("Perangkat audio yang tersedia:")
audio_capture.list_devices()

print("\n" + "=" * 60)
print("  MEMULAI PENGENALAN SUARA")
print("=" * 60)
print("\n🎤 Silakan berbicara dalam Bahasa Indonesia!")
print("\nContoh kalimat:")
print("  - Selamat pagi, apa kabar")
print("  - Saya sedang menguji sistem pengenalan suara")
print("  - Ini adalah tes untuk bahasa Indonesia")
print("  - Hari ini cuaca cerah sekali")
print("\nTekan CTRL+C untuk berhenti\n")
print("-" * 60 + "\n")

# Audio buffer for processing
audio_buffer = []
buffer_duration = 3.0  # Process every 3 seconds
sample_rate = 16000
samples_per_buffer = int(buffer_duration * sample_rate)

def process_audio(audio_data: bytes):
    """Collect audio and process when buffer is full"""
    # Convert bytes to int16 array
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    audio_buffer.extend(audio_array)
    
    # Process when we have enough samples
    if len(audio_buffer) >= samples_per_buffer:
        # Convert to float32 and normalize
        audio_float = np.array(audio_buffer[:samples_per_buffer], dtype=np.float32) / 32768.0
        
        # Clear buffer
        audio_buffer.clear()
        
        # Transcribe
        try:
            segments, info = model.transcribe(
                audio_float, 
                language="id",  # Indonesian
                beam_size=5,
                vad_filter=True,
            )
            
            # Get text from segments
            text = " ".join([segment.text for segment in segments]).strip()
            
            if text:
                display.add_final_text(text, "id", 0)
            else:
                print("\r(Tidak ada suara terdeteksi)" + " " * 20, end="", flush=True)
                
        except Exception as e:
            print(f"\nError processing audio: {e}")

audio_capture.callback = process_audio

try:
    # Start audio capture
    audio_capture.start()
    print("✓ Sistem siap, mulai berbicara!\n")
    
    # Keep running
    while True:
        time.sleep(0.1)
        
except KeyboardInterrupt:
    print("\n\n" + "=" * 60)
    print("  MENGHENTIKAN...")
    print("=" * 60)
    
finally:
    # Cleanup
    audio_capture.stop()
    
    print("\n✓ Sesi selesai")
    print(f"✓ Berhasil mentranskripsi {len(display.text_buffer)} ucapan\n")
    
    # Export transcript
    if display.text_buffer:
        filename = f"transcript_id_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        display.export_history(filename)
        print(f"✓ Transkrip disimpan ke {filename}\n")
