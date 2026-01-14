"""
Speech-to-Text Engine using Vosk
Real-time speech recognition with support for English and Indonesian
"""

import json
import time
from pathlib import Path
from typing import Optional, Dict, Callable
from vosk import Model, KaldiRecognizer
from config import VOSK_MODELS, AUDIO_CONFIG, DEFAULT_LANGUAGE


class VoskSTTEngine:
    """
    Vosk-based Speech-to-Text engine with multi-language support
    Optimized for real-time transcription on Raspberry Pi
    """
    
    def __init__(self, language: str = DEFAULT_LANGUAGE):
        """
        Initialize STT engine
        
        Args:
            language: Language code ('en' or 'id')
        """
        self.current_language = language
        self.sample_rate = AUDIO_CONFIG["sample_rate"]
        self.models: Dict[str, Model] = {}
        self.recognizer: Optional[KaldiRecognizer] = None
        
        # Performance tracking
        self.start_time = None
        self.audio_duration = 0
        
        # Load initial model
        self._load_model(language)
    
    def _load_model(self, language: str) -> bool:
        """
        Load a Vosk model for the specified language
        
        Args:
            language: Language code ('en' or 'id')
            
        Returns:
            bool: True if successful, False otherwise
        """
        if language in self.models:
            print(f"✓ Model for {language.upper()} already loaded")
            return True
        
        model_path = VOSK_MODELS[language]["path"]
        
        if not model_path.exists():
            print(f"✗ Model not found: {model_path}")
            print(f"  Run 'python src/model_downloader.py' to download models")
            return False
        
        try:
            print(f"Loading {language.upper()} model from {model_path}...")
            start = time.time()
            self.models[language] = Model(str(model_path))
            elapsed = time.time() - start
            print(f"✓ Model loaded in {elapsed:.2f}s")
            return True
        except Exception as e:
            print(f"✗ Error loading model: {e}")
            return False
    
    def set_language(self, language: str) -> bool:
        """
        Switch to a different language model
        
        Args:
            language: Language code ('en' or 'id')
            
        Returns:
            bool: True if successful, False otherwise
        """
        if language not in VOSK_MODELS:
            print(f"✗ Unsupported language: {language}")
            return False
        
        # Load model if not already loaded
        if language not in self.models:
            if not self._load_model(language):
                return False
        
        # Create new recognizer with the selected model
        self.current_language = language
        self.recognizer = KaldiRecognizer(
            self.models[language],
            self.sample_rate
        )
        
        # Enable partial results for real-time feedback
        self.recognizer.SetWords(True)
        self.recognizer.SetPartialWords(True)
        
        print(f"✓ Switched to {language.upper()} recognition")
        return True
    
    def process_audio(self, audio_data: bytes) -> Dict:
        """
        Process audio data and return recognition results
        
        Args:
            audio_data: Raw audio bytes (16-bit PCM)
            
        Returns:
            dict: Recognition result with keys:
                - partial: Partial recognition text (ongoing speech)
                - text: Final recognized text
                - timestamp: Processing timestamp
                - language: Current language
        """
        if not self.recognizer:
            self.set_language(self.current_language)
        
        result = {
            "partial": "",
            "text": "",
            "timestamp": time.time(),
            "language": self.current_language,
            "latency_ms": 0
        }
        
        start = time.time()
        
        # Process audio chunk
        if self.recognizer.AcceptWaveform(audio_data):
            # Final result - end of utterance
            res = json.loads(self.recognizer.Result())
            result["text"] = res.get("text", "")
        else:
            # Partial result - ongoing speech
            res = json.loads(self.recognizer.PartialResult())
            result["partial"] = res.get("partial", "")
        
        # Calculate latency
        result["latency_ms"] = (time.time() - start) * 1000
        
        return result
    
    def reset(self):
        """Reset the recognizer state"""
        if self.recognizer:
            self.recognizer = KaldiRecognizer(
                self.models[self.current_language],
                self.sample_rate
            )
            self.recognizer.SetWords(True)
            self.recognizer.SetPartialWords(True)
    
    def get_final_result(self) -> str:
        """
        Get any remaining final result from the recognizer
        
        Returns:
            str: Final recognized text
        """
        if self.recognizer:
            res = json.loads(self.recognizer.FinalResult())
            return res.get("text", "")
        return ""
    
    def preload_all_models(self):
        """Preload all language models for faster switching"""
        print("Preloading all models...")
        for lang in VOSK_MODELS.keys():
            self._load_model(lang)
        print("✓ All models preloaded")


class STTCallback:
    """
    Callback handler for real-time STT results
    Useful for processing recognition results asynchronously
    """
    
    def __init__(self, on_partial: Optional[Callable] = None, 
                 on_final: Optional[Callable] = None):
        """
        Initialize callback handler
        
        Args:
            on_partial: Callback for partial results (ongoing speech)
            on_final: Callback for final results (complete utterance)
        """
        self.on_partial = on_partial
        self.on_final = on_final
    
    def process_result(self, result: Dict):
        """
        Process a recognition result and trigger appropriate callbacks
        
        Args:
            result: Recognition result dictionary
        """
        if result["text"] and self.on_final:
            self.on_final(result["text"], result["language"], result["latency_ms"])
        elif result["partial"] and self.on_partial:
            self.on_partial(result["partial"], result["language"], result["latency_ms"])


if __name__ == "__main__":
    # Test STT engine
    import sys
    
    print("Testing Vosk STT Engine...")
    
    # Check if models exist
    models_exist = all(
        VOSK_MODELS[lang]["path"].exists() 
        for lang in VOSK_MODELS.keys()
    )
    
    if not models_exist:
        print("\n✗ Models not found!")
        print("Run: python src/model_downloader.py")
        sys.exit(1)
    
    # Test model loading
    engine = VoskSTTEngine(language="en")
    
    # Test language switching
    print("\nTesting language switching...")
    engine.set_language("id")
    engine.set_language("en")
    
    # Preload all models
    engine.preload_all_models()
    
    print("\n✓ STT Engine test completed")
    print("  Models loaded successfully")
    print("  Ready for real-time recognition")
