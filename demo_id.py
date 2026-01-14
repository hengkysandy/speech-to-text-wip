#!/usr/bin/env python3
"""
Indonesian Speech Recognition Demo
Test Indonesian language before deploying to Raspberry Pi
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from audio_capture import AudioCapture
from stt_engine import VoskSTTEngine
from display import TranscriptionDisplay
from config import VOSK_MODELS

print("\n" + "=" * 60)
print("  UJI COBA PENGENALAN SUARA - BAHASA INDONESIA")
print("  Indonesian Speech-to-Text Demo")
print("=" * 60 + "\n")

# Check if Indonesian model exists
if not VOSK_MODELS["id"]["path"].exists():
    print("✗ Model Bahasa Indonesia belum tersedia!")
    print(f"  Lokasi yang diharapkan: {VOSK_MODELS['id']['path']}")
    print("\nDownload model dengan:")
    print("  cd models")
    print("  curl -L -O https://alphacephei.com/vosk/models/vosk-model-id-0.22.zip")
    print("  unzip vosk-model-id-0.22.zip")
    sys.exit(1)

print("Menginisialisasi sistem...")
print("-" * 60)

# Initialize components
display = TranscriptionDisplay()
stt_engine = VoskSTTEngine(language="id")
audio_capture = AudioCapture()

print("✓ Semua komponen siap\n")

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
print("\nTekan CTRL+C untuk berhenti\n")
print("-" * 60 + "\n")

# Callback for audio
def process_audio(audio_data: bytes):
    result = stt_engine.process_audio(audio_data)
    
    if result["text"]:
        display.add_final_text(result["text"], "id", result["latency_ms"])
    elif result["partial"]:
        # Show partial results
        print(f"\r... {result['partial']}{' ' * 20}", end="", flush=True)

audio_capture.callback = process_audio

try:
    # Start audio capture
    audio_capture.start()
    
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
    
    # Get any remaining text
    final = stt_engine.get_final_result()
    if final:
        display.add_final_text(final, "id", 0)
    
    print("\n✓ Sesi selesai")
    print(f"✓ Berhasil mentranskripsi {len(display.text_buffer)} ucapan\n")
    
    # Export transcript
    if display.text_buffer:
        filename = f"transcript_id_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        display.export_history(filename)
        print(f"✓ Transkrip disimpan ke {filename}\n")
