"""
Language Manager for switching between English and Indonesian
Handles language detection and model switching
"""

from typing import List, Optional
from config import SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE


class LanguageManager:
    """
    Manages language switching for multi-lingual speech recognition
    """
    
    def __init__(self, default_language: str = DEFAULT_LANGUAGE):
        """
        Initialize language manager
        
        Args:
            default_language: Initial language code
        """
        self.current_language = default_language
        self.supported_languages = SUPPORTED_LANGUAGES
        self.language_names = {
            "en": "English",
            "id": "Indonesian (Bahasa Indonesia)"
        }
    
    def get_current_language(self) -> str:
        """
        Get the current active language
        
        Returns:
            str: Current language code
        """
        return self.current_language
    
    def get_language_name(self, lang_code: Optional[str] = None) -> str:
        """
        Get the full name of a language
        
        Args:
            lang_code: Language code (if None, uses current language)
            
        Returns:
            str: Full language name
        """
        code = lang_code or self.current_language
        return self.language_names.get(code, code.upper())
    
    def set_language(self, language: str) -> bool:
        """
        Set the current language
        
        Args:
            language: Language code to set
            
        Returns:
            bool: True if successful, False if unsupported
        """
        if language not in self.supported_languages:
            print(f"✗ Unsupported language: {language}")
            print(f"  Supported: {', '.join(self.supported_languages)}")
            return False
        
        self.current_language = language
        return True
    
    def toggle_language(self) -> str:
        """
        Toggle between available languages
        
        Returns:
            str: New current language code
        """
        current_idx = self.supported_languages.index(self.current_language)
        next_idx = (current_idx + 1) % len(self.supported_languages)
        self.current_language = self.supported_languages[next_idx]
        return self.current_language
    
    def get_next_language(self) -> str:
        """
        Get the next language in the cycle without switching
        
        Returns:
            str: Next language code
        """
        current_idx = self.supported_languages.index(self.current_language)
        next_idx = (current_idx + 1) % len(self.supported_languages)
        return self.supported_languages[next_idx]
    
    def list_languages(self) -> List[tuple]:
        """
        List all supported languages
        
        Returns:
            List of (code, name) tuples
        """
        return [(code, self.language_names[code]) for code in self.supported_languages]
    
    def auto_detect_language(self, text: str) -> Optional[str]:
        """
        Simple heuristic-based language detection
        (For future enhancement - could use proper language detection library)
        
        Args:
            text: Text to analyze
            
        Returns:
            str: Detected language code or None
        """
        if not text:
            return None
        
        # Simple heuristic: Check for Indonesian-specific words
        # This is a basic implementation - can be enhanced with proper detection
        indonesian_words = {
            'yang', 'dan', 'di', 'ini', 'itu', 'adalah', 'dengan', 
            'untuk', 'pada', 'dari', 'ke', 'akan', 'atau', 'juga',
            'ada', 'oleh', 'sudah', 'bisa', 'harus', 'lebih', 'seperti'
        }
        
        words = text.lower().split()
        indonesian_count = sum(1 for word in words if word in indonesian_words)
        
        # If more than 30% of words are Indonesian markers, guess Indonesian
        if len(words) > 0 and (indonesian_count / len(words)) > 0.3:
            return 'id'
        
        # Default to English
        return 'en'
    
    def format_language_display(self) -> str:
        """
        Format language info for display
        
        Returns:
            str: Formatted language string
        """
        return f"🌐 {self.get_language_name()} [{self.current_language.upper()}]"


if __name__ == "__main__":
    # Test language manager
    print("Testing Language Manager...\n")
    
    manager = LanguageManager()
    
    # Test current language
    print(f"Current language: {manager.format_language_display()}")
    
    # Test listing languages
    print("\nSupported languages:")
    for code, name in manager.list_languages():
        print(f"  [{code}] {name}")
    
    # Test toggling
    print("\nToggling language:")
    for _ in range(3):
        manager.toggle_language()
        print(f"  → {manager.format_language_display()}")
    
    # Test auto-detection
    print("\nTesting auto-detection:")
    test_texts = [
        "Hello, how are you today?",
        "Selamat pagi, apa kabar?",
        "Saya ingin pergi ke pasar untuk membeli sayuran",
        "This is a test of the speech recognition system"
    ]
    
    for text in test_texts:
        detected = manager.auto_detect_language(text)
        print(f"  '{text[:40]}...'")
        print(f"  → Detected: {manager.get_language_name(detected)}")
    
    print("\n✓ Language Manager test completed")
