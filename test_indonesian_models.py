#!/usr/bin/env python3
"""
Compare different models for Indonesian speech recognition
Tests: tiny, base, small, medium
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import whisper
from audio_capture import AudioCapture
import numpy as np

print("\n" + "=" * 70)
print("  PERBANDINGAN MODEL BAHASA INDONESIA")
print("  Indonesian Model Comparison Tool")
print("=" * 70 + "\n")

# Test sentences
TEST_SENTENCES = [
    "Selamat pagi, apa kabar?",
    "Saya sedang menguji sistem pengenalan suara",
    "Terima kasih banyak atas bantuannya",
    "Hari ini cuaca cerah sekali",
    "Saya ingin membuat alat untuk orang tuli",
]

# Models to test
MODELS = ["tiny", "base", "small"]  # Add "medium" if you have time/RAM

print("Model yang akan diuji:")
for model_name in MODELS:
    print(f"  - {model_name}")

print("\n" + "=" * 70)
print("  INSTRUKSI")
print("=" * 70)
print("\n1. Untuk setiap model, Anda akan diminta untuk mengucapkan 5 kalimat")
print("2. Ucapkan kalimat dengan jelas dalam Bahasa Indonesia")
print("3. Tunggu 3 detik antara setiap kalimat")
print("4. Hasil akan dibandingkan untuk akurasi dan kecepatan\n")

print("Kalimat yang akan diuji:")
for i, sentence in enumerate(TEST_SENTENCES, 1):
    print(f"  {i}. {sentence}")

input("\nTekan Enter untuk memulai...")

# Store results
results = {model_name: [] for model_name in MODELS}

for model_name in MODELS:
    print("\n" + "=" * 70)
    print(f"  TESTING MODEL: {model_name.upper()}")
    print("=" * 70 + "\n")
    
    print(f"Loading model '{model_name}'...")
    model = whisper.load_model(model_name)
    print(f"✓ Model loaded\n")
    
    audio_buffer = []
    recording_duration = 4.0  # Record 4 seconds per sentence
    sample_rate = 16000
    samples_needed = int(recording_duration * sample_rate)
    
    sentence_count = 0
    
    def process_audio(audio_data: bytes):
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        audio_buffer.extend(audio_array)
    
    # Initialize audio capture for this model test
    audio_capture = AudioCapture()
    audio_capture.callback = process_audio
    
    for i, expected_sentence in enumerate(TEST_SENTENCES, 1):
        print(f"\n[{i}/5] Ucapkan: \"{expected_sentence}\"")
        print("Merekam dalam 3... 2... 1...")
        time.sleep(3)
        
        # Clear buffer
        audio_buffer = []
        
        # Start recording
        audio_capture.start()
        
        print("🎤 BERBICARA SEKARANG!")
        time.sleep(recording_duration)
        
        audio_capture.stop()
        
        # Process the recorded audio
        if len(audio_buffer) > 0:
            audio_array = np.array(audio_buffer, dtype=np.int16)
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # Transcribe
            start_time = time.time()
            result = model.transcribe(
                audio_float,
                language="id",
                fp16=False,
                beam_size=5,
                best_of=5,
                temperature=0.0,
            )
            process_time = (time.time() - start_time) * 1000
            
            transcribed_text = result["text"].strip()
            confidence = min(100, max(0, (result.get("avg_logprob", -1) + 1) * 100))
            
            # Store result
            results[model_name].append({
                "expected": expected_sentence,
                "transcribed": transcribed_text,
                "confidence": confidence,
                "time_ms": process_time,
            })
            
            print(f"Hasil: {transcribed_text}")
            print(f"Confidence: {confidence:.1f}% | Time: {process_time:.0f}ms")
        else:
            print("⚠️  Tidak ada audio terdeteksi")
            results[model_name].append({
                "expected": expected_sentence,
                "transcribed": "",
                "confidence": 0,
                "time_ms": 0,
            })
    
    print(f"\n✓ Testing selesai untuk model '{model_name}'")
    
    # Cleanup
    del model
    time.sleep(1)

# Show comparison
print("\n\n" + "=" * 70)
print("  HASIL PERBANDINGAN")
print("=" * 70 + "\n")

for i, expected in enumerate(TEST_SENTENCES, 1):
    print(f"\n[{i}] Expected: \"{expected}\"")
    print("-" * 70)
    
    for model_name in MODELS:
        result = results[model_name][i-1]
        transcribed = result["transcribed"]
        confidence = result["confidence"]
        time_ms = result["time_ms"]
        
        # Simple accuracy check (not perfect, just for comparison)
        expected_lower = expected.lower()
        transcribed_lower = transcribed.lower()
        
        # Word-level accuracy
        expected_words = set(expected_lower.split())
        transcribed_words = set(transcribed_lower.split())
        
        if expected_words:
            word_accuracy = len(expected_words & transcribed_words) / len(expected_words) * 100
        else:
            word_accuracy = 0
        
        match_symbol = "✓" if word_accuracy >= 80 else "⚠" if word_accuracy >= 50 else "✗"
        
        print(f"{model_name:8} {match_symbol} {transcribed}")
        print(f"         └─ Words: {word_accuracy:.0f}% | Conf: {confidence:.0f}% | Time: {time_ms:.0f}ms")

# Summary statistics
print("\n\n" + "=" * 70)
print("  RINGKASAN")
print("=" * 70 + "\n")

print(f"{'Model':<10} {'Avg Conf':<12} {'Avg Time':<12} {'Recommendation'}")
print("-" * 70)

for model_name in MODELS:
    model_results = results[model_name]
    avg_confidence = sum(r["confidence"] for r in model_results) / len(model_results)
    avg_time = sum(r["time_ms"] for r in model_results) / len(model_results)
    
    # Recommendation
    if model_name == "tiny":
        rec = "Fast but less accurate"
    elif model_name == "base":
        rec = "Balanced"
    elif model_name == "small":
        rec = "BEST for Indonesian ⭐"
    elif model_name == "medium":
        rec = "Most accurate (slower)"
    else:
        rec = ""
    
    print(f"{model_name:<10} {avg_confidence:>5.1f}%      {avg_time:>6.0f}ms     {rec}")

print("\n" + "=" * 70)
print("Rekomendasi: Gunakan model 'small' untuk akurasi terbaik!")
print("=" * 70 + "\n")
