#!/usr/bin/env python3
"""
Quick demo - English only (for testing on Mac before moving to Raspberry Pi)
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
print("  SPEECH-TO-TEXT DEMO - English Only")
print("  Testing on macOS before Raspberry Pi deployment")
print("=" * 60 + "\n")

# Check if English model exists
if not VOSK_MODELS["en"]["path"].exists():
    print("✗ English model not found!")
    print(f"  Expected at: {VOSK_MODELS['en']['path']}")
    print("\nDownload it with:")
    print("  cd models")
    print("  curl -L -O https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip")
    print("  unzip vosk-model-small-en-us-0.15.zip")
    sys.exit(1)

print("Initializing system...")
print("-" * 60)

# Initialize components
display = TranscriptionDisplay()
stt_engine = VoskSTTEngine(language="en")
audio_capture = AudioCapture()

print("✓ All components initialized\n")

# List audio devices
print("Available audio devices:")
audio_capture.list_devices()

print("\n" + "=" * 60)
print("  STARTING SPEECH RECOGNITION")
print("=" * 60)
print("\n🎤 Speak into your microphone!")
print("\nCommands:")
print("  Press CTRL+C to stop\n")
print("-" * 60 + "\n")

# Callback for audio
def process_audio(audio_data: bytes):
    result = stt_engine.process_audio(audio_data)
    
    if result["text"]:
        display.add_final_text(result["text"], "en", result["latency_ms"])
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
    print("  STOPPING...")
    print("=" * 60)
    
finally:
    # Cleanup
    audio_capture.stop()
    
    # Get any remaining text
    final = stt_engine.get_final_result()
    if final:
        display.add_final_text(final, "en", 0)
    
    print("\n✓ Session ended")
    print(f"✓ Transcribed {len(display.text_buffer)} utterances\n")
    
    # Export transcript
    if display.text_buffer:
        filename = f"transcript_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        display.export_history(filename)
        print(f"✓ Transcript saved to {filename}\n")
