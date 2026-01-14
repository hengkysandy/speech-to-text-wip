#!/usr/bin/env python3
"""
Advanced Indonesian Speech Recognition
With preprocessing and multiple accuracy strategies
"""

import sys
import time
import wave
import tempfile
from pathlib import Path
import re

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import whisper
from audio_capture import AudioCapture
from display import TranscriptionDisplay
import numpy as np

print("\n" + "=" * 60)
print("  PENGENALAN SUARA BAHASA INDONESIA (ADVANCED)")
print("  Indonesian Speech Recognition (Advanced Mode)")
print("=" * 60 + "\n")

print("Loading Whisper model (small - optimized for Indonesian)...")
print("(First time may take a minute to download ~460MB)")
print("-" * 60)

# Load model - small is best for Indonesian
model = whisper.load_model("small")

print("✓ Model loaded\n")

# Indonesian-specific corrections for common errors
INDONESIAN_CORRECTIONS = {
    # Common misheard words
    "sepak bola": ["sepak bola", "se pak bola", "sepakbola"],
    "selamat pagi": ["selamat pagi", "slamat pagi", "selamat pa gi"],
    "selamat siang": ["selamat siang", "slamat siang", "selamat si ang"],
    "selamat malam": ["selamat malam", "slamat malam", "selamat ma lam"],
    "terima kasih": ["terima kasih", "trima kasih", "terima kasi"],
    "sama-sama": ["sama-sama", "samasama", "sama sama"],
    "tidak apa-apa": ["tidak apa-apa", "tidak apa apa", "tidakapa-apa"],
    
    # Numbers
    "satu": ["satu", "sa tu"],
    "dua": ["dua", "du a"],
    "tiga": ["tiga", "ti ga"],
    "empat": ["empat", "em pat"],
    "lima": ["lima", "li ma"],
    "enam": ["enam", "e nam"],
    "tujuh": ["tujuh", "tu juh"],
    "delapan": ["delapan", "de la pan"],
    "sembilan": ["sembilan", "sem bi lan"],
    "sepuluh": ["sepuluh", "se pu luh"],
    
    # Common phrases
    "apa kabar": ["apa kabar", "apa ka bar", "apakabar"],
    "baik-baik saja": ["baik-baik saja", "baik baik saja", "baikbaik saja"],
    "bagaimana": ["bagaimana", "bagai mana", "bagai ma na"],
    "di mana": ["di mana", "dimana", "di ma na"],
    "ke mana": ["ke mana", "kemana", "ke ma na"],
    "dari mana": ["dari mana", "darimana", "dari ma na"],
}

def fix_indonesian_text(text: str) -> str:
    """Apply Indonesian-specific corrections"""
    text_lower = text.lower()
    
    # Apply corrections
    for correct, variants in INDONESIAN_CORRECTIONS.items():
        for variant in variants:
            if variant in text_lower and variant != correct:
                # Replace while preserving case
                text = re.sub(
                    r'\b' + re.escape(variant) + r'\b',
                    correct,
                    text,
                    flags=re.IGNORECASE
                )
    
    # Fix common spacing issues
    text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
    text = re.sub(r'\s+([.,!?])', r'\1', text)  # Remove space before punctuation
    
    return text.strip()

def preprocess_audio(audio: np.ndarray) -> np.ndarray:
    """Preprocess audio for better recognition"""
    # Normalize volume
    max_val = np.abs(audio).max()
    if max_val > 0:
        audio = audio * (0.95 / max_val)
    
    # Note: scipy filtering removed due to dtype compatibility issues
    # Volume normalization alone provides good results
    
    return audio

# Audio callback will be set after we define the function
display = TranscriptionDisplay()
audio_capture = None  # Will initialize after defining process_audio

# List audio devices (create temp capture just for listing)
temp_capture = AudioCapture()
print("Perangkat audio yang tersedia:")
temp_capture.list_devices()
temp_capture.audio.terminate()

print("\n" + "=" * 60)
print("  MEMULAI PENGENALAN SUARA")
print("=" * 60)
print("\n🎤 Silakan berbicara dalam Bahasa Indonesia!")
print("\nContoh kalimat:")
print("  - Selamat pagi, apa kabar?")
print("  - Saya sedang menguji sistem pengenalan suara")
print("  - Ini adalah tes untuk bahasa Indonesia")
print("  - Hari ini cuaca cerah sekali")
print("  - Terima kasih banyak atas bantuannya")
print("\nTekan CTRL+C untuk berhenti\n")
print("-" * 60 + "\n")

# Audio buffer for processing
audio_buffer = []
buffer_duration = 6.0  # 6 seconds for better context
sample_rate = 16000
samples_per_buffer = int(buffer_duration * sample_rate)

# Statistics
transcription_count = 0
total_confidence = 0

def process_audio(audio_data: bytes):
    """Collect audio and process when buffer is full"""
    global audio_buffer, transcription_count, total_confidence
    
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
        
        # Preprocess audio
        try:
            audio_float = preprocess_audio(audio_float)
        except Exception as e:
            print(f"\nPreprocessing warning: {e}")
        
        # Transcribe with best settings for Indonesian
        try:
            start_time = time.time()
            
            result = model.transcribe(
                audio_float, 
                language="id",  # Indonesian
                fp16=False,
                beam_size=10,  # Higher beam search
                best_of=10,    # More candidates
                temperature=0.0,  # Deterministic
                patience=2.0,  # Wait longer
                compression_ratio_threshold=2.4,  # Filter gibberish
                logprob_threshold=-1.0,  # Confident predictions only
                no_speech_threshold=0.6,  # Better silence detection
                condition_on_previous_text=True,  # Use context from previous
            )
            
            process_time = (time.time() - start_time) * 1000
            
            text = result["text"].strip()
            
            if text:
                # Apply Indonesian corrections
                corrected_text = fix_indonesian_text(text)
                
                # Calculate confidence from avg_logprob
                confidence = min(100, max(0, (result.get("avg_logprob", -1) + 1) * 100))
                
                # Show comparison if corrections were made
                if corrected_text != text:
                    print(f"\nOriginal: {text}")
                    print(f"Corrected: {corrected_text}")
                
                display.add_final_text(corrected_text, "id", process_time)
                
                # Update statistics
                transcription_count += 1
                total_confidence += confidence
                avg_confidence = total_confidence / transcription_count
                
                print(f"[Confidence: {confidence:.0f}% | Avg: {avg_confidence:.0f}% | Time: {process_time:.0f}ms]\n")
            else:
                print("\r(Menunggu suara...)" + " " * 30, end="", flush=True)
                
        except Exception as e:
            print(f"\nError: {e}")

# Initialize audio capture with callback AFTER process_audio is defined
audio_capture = AudioCapture()
audio_capture.callback = process_audio

# Start audio capture
try:
    audio_capture.start()
    
    # Keep running
    while True:
        time.sleep(0.1)
        
except KeyboardInterrupt:
    print("\n\nMenghentikan...")
    audio_capture.stop()
    
    # Show statistics
    if transcription_count > 0:
        avg_conf = total_confidence / transcription_count
        print(f"\n" + "=" * 60)
        print(f"Statistik:")
        print(f"  Total transkripsi: {transcription_count}")
        print(f"  Rata-rata confidence: {avg_conf:.1f}%")
        print("=" * 60)
    
    print("\nSampai jumpa! 👋")
    
    # Save transcript
    if display.text_buffer:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"transcript_id_{timestamp}.txt"
        display.export_history(filename)
        print(f"Transkrip disimpan: {filename}")

except Exception as e:
    print(f"\nError: {e}")
    audio_capture.stop()
    import traceback
    traceback.print_exc()
