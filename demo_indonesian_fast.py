#!/usr/bin/env python3
"""
Fast Indonesian Speech Recognition Demo
Optimized for speed while maintaining good accuracy
Uses base model for ~500-800ms latency
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import whisper
import numpy as np
import time
from datetime import datetime
from audio_capture import AudioCapture
from display import TranscriptionDisplay

class FastIndonesianSTT:
    def __init__(self):
        # Use base model for speed (still 85-88% accuracy)
        print("\n" + "="*60)
        print("  FAST INDONESIAN SPEECH RECOGNITION")
        print("  Optimized for low latency (~500-800ms)")
        print("="*60 + "\n")
        
        print("Loading Whisper base model (faster)...")
        print("(First time may download ~150MB)")
        print("-"*60)
        self.model = whisper.load_model("base")
        print("✓ Model loaded\n")
        
        self.display = TranscriptionDisplay()
        self.audio_capture = None
        
        # Faster settings
        self.buffer = []
        self.buffer_duration = 3.0  # Shorter buffer for faster response
        self.sample_rate = 16000
        self.samples_needed = int(self.buffer_duration * self.sample_rate)
        
        # Statistics
        self.transcription_count = 0
        self.total_time = 0
        
    def process_audio(self, audio_data: bytes):
        """Process audio with optimized settings for speed"""
        # Convert to numpy array
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        self.buffer.extend(audio_array)
        
        # Process when buffer is full
        if len(self.buffer) >= self.samples_needed:
            # Get audio segment
            audio_segment = np.array(self.buffer[:self.samples_needed], dtype=np.int16)
            self.buffer = []
            
            # Convert to float32 and normalize
            audio_float = audio_segment.astype(np.float32) / 32768.0
            
            # Check if there's actual sound
            if np.abs(audio_float).max() < 0.01:
                print("\r(Menunggu suara...)" + " "*30, end="", flush=True)
                return
            
            # Transcribe with fast settings
            try:
                start_time = time.time()
                
                result = self.model.transcribe(
                    audio_float,
                    language='id',
                    fp16=False,
                    beam_size=5,      # Reduced from 10 for speed
                    best_of=3,        # Reduced from 10 for speed
                    temperature=0.0,
                    compression_ratio_threshold=2.4,
                    logprob_threshold=-1.0,
                    no_speech_threshold=0.6,
                    condition_on_previous_text=True
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                
                text = result['text'].strip()
                if text:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    confidence = min(100, max(0, (result.get("avg_logprob", -1) + 1) * 100))
                    
                    # Update statistics
                    self.transcription_count += 1
                    self.total_time += elapsed_ms
                    avg_time = self.total_time / self.transcription_count
                    
                    # Display result
                    self.display.add_final_text(text, "id", elapsed_ms)
                    
                    print(f"[⚡ {elapsed_ms:.0f}ms | Avg: {avg_time:.0f}ms | Conf: {confidence:.0f}%]\n")
                else:
                    print("\r(Menunggu suara...)" + " "*30, end="", flush=True)
                    
            except Exception as e:
                print(f"\nError: {e}")
    
    def run(self):
        """Start the STT system"""
        # List devices
        temp_capture = AudioCapture()
        print("Perangkat audio yang tersedia:")
        temp_capture.list_devices()
        temp_capture.audio.terminate()
        
        print("\n" + "="*60)
        print("  MEMULAI PENGENALAN SUARA")
        print("="*60)
        print("\n🎤 Silakan berbicara dalam Bahasa Indonesia!")
        print("\nOptimized for SPEED:")
        print("  - Base model (85-88% accuracy)")
        print("  - 3-second buffer (fast response)")
        print("  - Target: 500-800ms latency")
        print("\nTekan CTRL+C untuk berhenti\n")
        print("-"*60 + "\n")
        
        # Initialize audio capture with callback
        self.audio_capture = AudioCapture()
        self.audio_capture.callback = self.process_audio
        
        try:
            self.audio_capture.start()
            print("✓ Sistem siap, silakan berbicara!\n")
            
            # Keep running
            while True:
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n\nMenghentikan...")
            self.audio_capture.stop()
            
            # Show statistics
            if self.transcription_count > 0:
                avg_time = self.total_time / self.transcription_count
                print(f"\n" + "="*60)
                print(f"Statistik:")
                print(f"  Total transkripsi: {self.transcription_count}")
                print(f"  Rata-rata waktu proses: {avg_time:.0f}ms")
                print(f"  Target: 500-800ms | Actual: {avg_time:.0f}ms")
                
                if avg_time < 500:
                    print(f"  Status: ⚡ SANGAT CEPAT!")
                elif avg_time < 1000:
                    print(f"  Status: ✅ CEPAT (Real-time)")
                elif avg_time < 2000:
                    print(f"  Status: ⚠️  Acceptable")
                else:
                    print(f"  Status: ❌ Terlalu lambat")
                    
                print("="*60)
            
            print("\nSampai jumpa! 👋")
            
            # Save transcript
            if self.display.text_buffer:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"transcript_id_fast_{timestamp}.txt"
                self.display.export_history(filename)
                print(f"Transkrip disimpan: {filename}\n")
                
        except Exception as e:
            print(f"\nError: {e}")
            if self.audio_capture:
                self.audio_capture.stop()
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    stt = FastIndonesianSTT()
    stt.run()
