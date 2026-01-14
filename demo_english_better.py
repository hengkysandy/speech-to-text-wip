#!/usr/bin/env python3
"""
Improved English demo with better accuracy
Uses larger Whisper model for fewer errors
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import whisper
from audio_capture import AudioCapture
from display import TranscriptionDisplay
import numpy as np

print("\n" + "=" * 60)
print("  HIGH ACCURACY ENGLISH SPEECH RECOGNITION")
print("  Using Whisper Base Model")
print("=" * 60 + "\n")

print("Loading Whisper model (base - better accuracy)...")
print("(First time may take a minute to download ~150MB)")
print("-" * 60)

# Load model - "base" is more accurate than "tiny"
model = whisper.load_model("base")

print("✓ Model loaded\n")

# Initialize components
display = TranscriptionDisplay()
audio_capture = AudioCapture()

# List audio devices
print("Available audio devices:")
audio_capture.list_devices()

print("\n" + "=" * 60)
print("  STARTING SPEECH RECOGNITION")
print("=" * 60)
print("\n🎤 Speak clearly into your microphone!")
print("\nTips for better accuracy:")
print("  - Speak at a moderate pace")
print("  - Position mic 15-30cm from mouth")
print("  - Minimize background noise")
print("  - Use complete sentences")
print("\nPress CTRL+C to stop\n")
print("-" * 60 + "\n")

# Audio buffer for processing
audio_buffer = []
buffer_duration = 5.0  # Process every 5 seconds (more context = better accuracy)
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
        
        # Transcribe with better settings
        try:
            result = model.transcribe(
                audio_float, 
                language="en",  # English
                fp16=False,
                beam_size=5,      # Better accuracy
                best_of=5,        # More candidates
                temperature=0.0,  # Deterministic
            )
            
            text = result["text"].strip()
            
            if text:
                # Show confidence/quality indicator
                segments = result.get("segments", [])
                avg_logprob = sum(s.get("avg_logprob", 0) for s in segments) / len(segments) if segments else 0
                confidence = "High" if avg_logprob > -0.5 else "Medium" if avg_logprob > -1.0 else "Low"
                
                display.add_final_text(f"{text} [{confidence} confidence]", "en", 0)
            else:
                print("\r(Waiting for speech...)" + " " * 30, end="", flush=True)
                
        except Exception as e:
            print(f"\nError: {e}")

audio_capture.callback = process_audio

try:
    # Start audio capture
    audio_capture.start()
    print("✓ System ready, start speaking!\n")
    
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
    
    print("\n✓ Session ended")
    print(f"✓ Transcribed {len(display.text_buffer)} utterances\n")
    
    # Export transcript
    if display.text_buffer:
        filename = f"transcript_en_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        display.export_history(filename)
        print(f"✓ Transcript saved to {filename}\n")
