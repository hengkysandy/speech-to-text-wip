#!/usr/bin/env python3
"""
Quick test of audio capture and system dependencies on macOS
No models required - just tests the audio pipeline
"""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("=" * 60)
print("  QUICK SYSTEM TEST - macOS")
print("=" * 60)
print()

# Test 1: Import dependencies
print("1. Testing imports...")
try:
    import pyaudio
    print("   ✓ PyAudio")
except ImportError as e:
    print(f"   ✗ PyAudio: {e}")
    sys.exit(1)

try:
    import numpy
    print("   ✓ NumPy")
except ImportError as e:
    print(f"   ✗ NumPy: {e}")

try:
    import vosk
    print("   ✓ Vosk")
except ImportError as e:
    print(f"   ✗ Vosk: {e}")

try:
    import webrtcvad
    print("   ✓ WebRTC VAD")
except ImportError as e:
    print(f"   ✗ WebRTC VAD: {e}")

print()

# Test 2: List audio devices
print("2. Detecting audio devices...")
try:
    from audio_capture import AudioCapture
    
    capture = AudioCapture()
    capture.list_devices()
    capture.audio.terminate()
    print("   ✓ Audio system working")
except Exception as e:
    print(f"   ✗ Audio system error: {e}")

print()

# Test 3: Check models
print("3. Checking models...")
from config import VOSK_MODELS

models_ready = []
models_missing = []

for lang, info in VOSK_MODELS.items():
    if info["path"].exists():
        models_ready.append(lang.upper())
        print(f"   ✓ {lang.upper()} model ready at {info['path']}")
    else:
        models_missing.append(lang.upper())
        print(f"   ⏳ {lang.upper()} model not found (will download)")

print()

# Test 4: Quick audio capture test
print("4. Testing audio capture (5 seconds)...")
print("   Speak into your microphone!")
try:
    from audio_capture import AudioCapture
    import time
    
    with AudioCapture() as cap:
        cap.start()
        print()
        start = time.time()
        
        while time.time() - start < 5:
            audio = cap.read(timeout=0.1)
            if audio:
                level = cap.get_audio_levels(audio)
                bars = int(level / 5)
                print(f"\r   Audio Level: {'█' * bars}{' ' * (20 - bars)} {level:.1f}%", end="")
            time.sleep(0.05)
        
        print("\n   ✓ Audio capture working!")
        
except Exception as e:
    print(f"\n   ✗ Audio capture error: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("  TEST SUMMARY")
print("=" * 60)
print()

if models_ready:
    print(f"✅ Ready to test with: {', '.join(models_ready)}")
    print("   Run: python src/main.py")
elif models_missing:
    print(f"⏳ Need to download models: {', '.join(models_missing)}")
    print("   Downloading in progress...")
    print("   Once complete, run: python src/main.py")
    
print()
print("💡 Tip: Make sure your microphone is connected and")
print("   system audio permissions are granted to Terminal")
print()
print("=" * 60)
