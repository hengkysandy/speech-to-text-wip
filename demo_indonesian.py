#!/usr/bin/env python3
"""
Indonesian Speech Recognition using OpenAI Whisper
Best Indonesian support!
"""

import sys
import time
import wave
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import whisper
from audio_capture import AudioCapture
from display import TranscriptionDisplay
import numpy as np

print("\n" + "=" * 60)
print("  PENGENALAN SUARA BAHASA INDONESIA")
print("  Indonesian Speech Recognition (Whisper)")
print("=" * 60 + "\n")

print("Loading Whisper model (small - high accuracy for Indonesian)...")
print("(First time may take a minute to download ~460MB)")
print("-" * 60)

# Load model - "small" is much better for Indonesian than base
# Options: tiny (fast), base (ok), small (BEST for Indonesian), medium (slower)
model = whisper.load_model("small")

print("✓ Model loaded\n")

# Audio callback function (defined before AudioCapture init)
def process_audio(audio_data: bytes):
    """Collect audio and process when buffer is full"""
    global audio_buffer
    
    # Convert bytes to int16 array
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    audio_buffer.extend(audio_array)
    
    # Process when we have enough samples
    if len(audio_buffer) >= samples_per_buffer:
        # Get audio segment
        audio_segment = np.array(audio_buffer[:samples_per_buffer], dtype=np.int16)
        
        # Clear buffer
        audio_buffer = []
        
        # Convert to float32 and normalize
        audio_float = audio_segment.astype(np.float32) / 32768.0
        
        # Transcribe with better settings for accuracy
        try:
            result = model.transcribe(
                audio_float, 
                language="id",  # Indonesian
                fp16=False,
                beam_size=10,  # Higher beam search for better accuracy
                best_of=10,    # More candidates to choose from
                temperature=0.0,  # Deterministic output
                patience=2.0,  # Wait longer for better results
                compression_ratio_threshold=2.4,  # Filter gibberish
                logprob_threshold=-1.0,  # Only confident predictions
                no_speech_threshold=0.6,  # Better silence detection
            )
            
            text = result["text"].strip()
            
            if text:
                display.add_final_text(text, "id", 0)
            else:
                print("\r(Menunggu suara...)" + " " * 30, end="", flush=True)
                
        except Exception as e:
            print(f"\nError: {e}")

# Initialize components (without callback first)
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
print("  - Selamat pagi, apa kabar?")
print("  - Saya sedang menguji sistem pengenalan suara")
print("  - Ini adalah tes untuk bahasa Indonesia")
print("  - Hari ini cuaca cerah sekali")
print("  - Saya ingin membuat alat untuk orang tuli")
print("\nTekan CTRL+C untuk berhenti\n")
print("-" * 60 + "\n")

# Audio buffer for processing
audio_buffer = []
buffer_duration = 6.0  # Process every 6 seconds (longer = more context for Indonesian)
sample_rate = 16000
samples_per_buffer = int(buffer_duration * sample_rate)

def process_audio(audio_data: bytes):
    """Collect audio and process when buffer is full"""
    global audio_buffer
    
    # Convert bytes to int16 array
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    audio_buffer.extend(audio_array)
    
    # Process when we have enough samples
    if len(audio_buffer) >= samples_per_buffer:
        # Get audio segment
        audio_segment = np.array(audio_buffer[:samples_per_buffer], dtype=np.int16)
        
        # Clear buffer
        audio_buffer = []
        
        # Convert to float32 and normalize
        audio_float = audio_segment.astype(np.float32) / 32768.0
        
        # Transcribe with better settings for accuracy
        try:
            result = model.transcribe(
                audio_float, 
                language="id",  # Indonesian
                fp16=False,
                beam_size=10,  # Higher beam search for better accuracy
                best_of=10,    # More candidates to choose from
                temperature=0.0,  # Deterministic output
                patience=2.0,  # Wait longer for better results
                compression_ratio_threshold=2.4,  # Filter gibberish
                logprob_threshold=-1.0,  # Only confident predictions
                no_speech_threshold=0.6,  # Better silence detection
            )
            
            text = result["text"].strip()
            
            if text:
                display.add_final_text(text, "id", 0)
            else:
                print("\r(Menunggu suara...)" + " " * 30, end="", flush=True)
                
        except Exception as e:
            print(f"\nError: {e}")

# Set the callback after defining it
audio_capture.callback = process_audio

try:
    # Start audio capture
    audio_capture.start()
    print("✓ Sistem siap, silakan berbicara!\n")
    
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
