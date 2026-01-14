#!/usr/bin/env python3
"""
Improved Indonesian Speech Recognition
Anti-Hallucination Mode - Filters common YouTube phrases
Optimized for accuracy and real-world conversation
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

class ImprovedIndonesianSTT:
    def __init__(self):
        print("\n" + "="*60)
        print("  IMPROVED INDONESIAN SPEECH RECOGNITION")
        print("  Anti-Hallucination Mode")
        print("="*60 + "\n")
        
        print("Loading Whisper small model (anti-hallucination)...")
        print("(First time may download ~460MB)")
        print("-"*60)
        self.model = whisper.load_model("small")
        print("✓ Model loaded\n")
        
        self.display = TranscriptionDisplay()
        self.audio_capture = None
        
        # Optimized settings
        self.buffer = []
        self.buffer_duration = 4.0  # 4 seconds for better context
        self.sample_rate = 16000
        self.samples_needed = int(self.buffer_duration * self.sample_rate)
        
        # Track previous text to avoid repetition
        self.previous_text = ""
        
        # Statistics
        self.transcription_count = 0
        self.hallucination_count = 0
        self.total_time = 0
        
        # Common hallucination phrases (mostly from YouTube training data)
        self.hallucinations = [
            "terima kasih kerana menonton",
            "terima kasih kerana",
            "terima kasih karena menonton",
            "terima kasih sudah menonton",
            "sampai jumpa di video selanjutnya",
            "sampai jumpa di belakang",
            "jangan lupa subscribe",
            "like dan subscribe",
            "subscribe channel ini",
            "sekian dari saya",
            "wassalamualaikum",  # Often appears incorrectly
        ]
        
    def is_hallucination(self, text):
        """Check if text is a common hallucination phrase"""
        text_lower = text.lower().strip()
        
        # Check for exact phrase matches
        for phrase in self.hallucinations:
            if phrase in text_lower:
                return True
        
        # Check if it's just "terima kasih" repeated (common hallucination)
        words = text_lower.split()
        if words.count("terima") >= 2 and words.count("kasih") >= 2:
            return True
            
        return False
        
    def process_audio(self, audio_data: bytes):
        """Process audio with anti-hallucination settings"""
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        self.buffer.extend(audio_array)
        
        if len(self.buffer) >= self.samples_needed:
            audio_segment = np.array(self.buffer[:self.samples_needed], dtype=np.int16)
            self.buffer = []
            
            audio_float = audio_segment.astype(np.float32) / 32768.0
            
            # Normalize volume to help with low audio
            max_val = np.abs(audio_float).max()
            if max_val > 0:
                audio_float = audio_float * (0.9 / max_val)
            
            # Check for actual speech energy
            energy = np.abs(audio_float).mean()
            if energy < 0.01:
                print("\r(Menunggu suara...)" + " "*30, end="", flush=True)
                return
            
            try:
                start_time = time.time()
                
                # Anti-hallucination transcription settings
                result = self.model.transcribe(
                    audio_float,
                    language='id',
                    fp16=False,
                    
                    # Balanced speed/accuracy
                    beam_size=7,
                    best_of=5,
                    temperature=0.0,  # Deterministic output
                    
                    # STRICTER thresholds to reject hallucinations
                    compression_ratio_threshold=2.0,  # Was 2.4, now stricter
                    logprob_threshold=-0.8,            # Was -1.0, now stricter
                    no_speech_threshold=0.7,           # Was 0.6, higher threshold
                    
                    # IMPORTANT: Disable previous text conditioning to avoid repetition
                    condition_on_previous_text=False,
                    
                    # Initial prompt to guide model away from YouTube content
                    initial_prompt="Ini adalah percakapan sehari-hari dalam bahasa Indonesia.",
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                
                text = result['text'].strip()
                confidence = result.get('avg_logprob', -1)
                
                # Process the result
                if text:
                    # Check if it's a hallucination
                    if self.is_hallucination(text):
                        self.hallucination_count += 1
                        print(f"\n⚠️  [FILTERED HALLUCINATION]: {text}")
                        print(f"    (This is a common YouTube phrase, likely not what you said)")
                        return
                    
                    # Check if it's just a repetition of previous text
                    if text == self.previous_text:
                        print(f"\r(Repetition filtered)" + " "*30, end="", flush=True)
                        return
                    
                    # Valid transcription!
                    self.transcription_count += 1
                    self.total_time += elapsed_ms
                    avg_time = self.total_time / self.transcription_count
                    
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    confidence_pct = min(100, max(0, (confidence + 1) * 100))
                    
                    # Display result
                    self.display.add_final_text(text, "id", elapsed_ms)
                    
                    # Speed indicator
                    if elapsed_ms < 1000:
                        speed_icon = "⚡"
                    elif elapsed_ms < 1500:
                        speed_icon = "✅"
                    elif elapsed_ms < 2000:
                        speed_icon = "⚠️"
                    else:
                        speed_icon = "🐌"
                    
                    print(f"[{speed_icon} {elapsed_ms:.0f}ms | Avg: {avg_time:.0f}ms | Conf: {confidence_pct:.0f}%]\n")
                    
                    self.previous_text = text
                else:
                    print("\r(Menunggu suara...)" + " "*30, end="", flush=True)
                    
            except Exception as e:
                print(f"\nError: {e}")
    
    def run(self):
        """Start the STT system"""
        temp_capture = AudioCapture()
        print("Perangkat audio yang tersedia:")
        temp_capture.list_devices()
        temp_capture.audio.terminate()
        
        print("\n" + "="*60)
        print("  MEMULAI PENGENALAN SUARA")
        print("="*60)
        print("\n🎤 Silakan berbicara dalam Bahasa Indonesia!")
        print("\nANTI-HALLUCINATION MODE:")
        print("  - Small model (88-90% accuracy)")
        print("  - 4-second buffer")
        print("  - Filters YouTube training phrases")
        print("  - Stricter confidence thresholds")
        print("  - Target: 1000-1500ms latency")
        print("\n💡 Say REAL Indonesian sentences (not YouTube phrases!):")
        print("  ✅ 'Hari ini saya ingin makan nasi goreng'")
        print("  ✅ 'Bagaimana kabar kamu hari ini?'")
        print("  ✅ 'Saya sedang belajar membuat aplikasi'")
        print("  ❌ 'Terima kasih kerana menonton' (will be filtered)")
        print("\nTekan CTRL+C untuk berhenti\n")
        print("-"*60 + "\n")
        
        self.audio_capture = AudioCapture()
        self.audio_capture.callback = self.process_audio
        
        try:
            self.audio_capture.start()
            print("✓ Sistem siap, silakan berbicara!\n")
            
            while True:
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n\nMenghentikan...")
            self.audio_capture.stop()
            
            if self.transcription_count > 0 or self.hallucination_count > 0:
                avg_time = self.total_time / self.transcription_count if self.transcription_count > 0 else 0
                print(f"\n" + "="*60)
                print(f"Statistik:")
                print(f"  Valid transkripsi: {self.transcription_count}")
                print(f"  Hallucinations filtered: {self.hallucination_count}")
                
                if self.transcription_count > 0:
                    hallucination_pct = (self.hallucination_count / (self.transcription_count + self.hallucination_count)) * 100
                    print(f"  Filter rate: {hallucination_pct:.1f}%")
                    print(f"  Rata-rata waktu proses: {avg_time:.0f}ms")
                    
                print("="*60)
            
            print("\nSampai jumpa! 👋")
            
            if self.display.text_buffer:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"transcript_id_improved_{timestamp}.txt"
                self.display.export_history(filename)
                print(f"Transkrip disimpan: {filename}\n")
                
        except Exception as e:
            print(f"\nError: {e}")
            if self.audio_capture:
                self.audio_capture.stop()
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    stt = ImprovedIndonesianSTT()
    stt.run()
