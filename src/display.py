"""
Display module for showing transcription results
Optimized for console and AR display output
"""

import time
from collections import deque
from typing import List, Optional
from config import DISPLAY_CONFIG


class TranscriptionDisplay:
    """
    Manages display of transcription results with support for:
    - Real-time partial results
    - Scrolling text buffer
    - Word wrapping for AR displays
    - Text formatting
    """
    
    def __init__(self, max_lines: Optional[int] = None, 
                 max_chars_per_line: Optional[int] = None):
        """
        Initialize display manager
        
        Args:
            max_lines: Maximum lines to display (default from config)
            max_chars_per_line: Maximum characters per line (default from config)
        """
        self.max_lines = max_lines or DISPLAY_CONFIG["max_lines"]
        self.max_chars_per_line = max_chars_per_line or DISPLAY_CONFIG["max_chars_per_line"]
        self.show_partial = DISPLAY_CONFIG["show_partial"]
        
        # Text buffers
        self.text_buffer: deque = deque(maxlen=100)  # Store full history
        self.current_partial = ""
        self.last_final = ""
        
        # Display state
        self.display_lines: deque = deque(maxlen=self.max_lines)
        
    def add_partial_text(self, text: str, language: str, latency_ms: float):
        """
        Add partial recognition result (ongoing speech)
        
        Args:
            text: Partial recognition text
            language: Language code
            latency_ms: Processing latency in milliseconds
        """
        if not text or not self.show_partial:
            return
        
        self.current_partial = text
        self._update_display()
    
    def add_final_text(self, text: str, language: str, latency_ms: float):
        """
        Add final recognition result (complete utterance)
        
        Args:
            text: Final recognition text
            language: Language code
            latency_ms: Processing latency in milliseconds
        """
        if not text:
            return
        
        # Store in buffer with metadata
        timestamp = time.strftime("%H:%M:%S")
        entry = {
            "text": text,
            "language": language,
            "timestamp": timestamp,
            "latency_ms": latency_ms
        }
        self.text_buffer.append(entry)
        
        # Clear partial and update display
        self.current_partial = ""
        self.last_final = text
        self._update_display()
        
        # Print to console
        self._print_final(entry)
    
    def _wrap_text(self, text: str) -> List[str]:
        """
        Wrap text to fit display width
        
        Args:
            text: Text to wrap
            
        Returns:
            List of wrapped lines
        """
        if len(text) <= self.max_chars_per_line:
            return [text]
        
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line) + len(word) + 1 <= self.max_chars_per_line:
                current_line += (" " if current_line else "") + word
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def _update_display(self):
        """Update the display lines buffer"""
        self.display_lines.clear()
        
        # Add recent final results
        for entry in list(self.text_buffer)[-self.max_lines:]:
            wrapped_lines = self._wrap_text(entry["text"])
            for line in wrapped_lines:
                self.display_lines.append(line)
        
        # Add current partial if available
        if self.current_partial and self.show_partial:
            wrapped_partial = self._wrap_text(self.current_partial)
            for line in wrapped_partial:
                self.display_lines.append(f"... {line}")
    
    def _print_final(self, entry: dict):
        """
        Print final result to console
        
        Args:
            entry: Text entry with metadata
        """
        lang_flag = "🇺🇸" if entry["language"] == "en" else "🇮🇩"
        latency_str = f"({entry['latency_ms']:.0f}ms)" if DISPLAY_CONFIG.get("show_latency") else ""
        
        print(f"\n{lang_flag} [{entry['timestamp']}] {latency_str}")
        print(f"  {entry['text']}")
    
    def get_display_lines(self) -> List[str]:
        """
        Get current display lines for AR display
        
        Returns:
            List of lines to display
        """
        return list(self.display_lines)
    
    def clear(self):
        """Clear all buffers and display"""
        self.text_buffer.clear()
        self.display_lines.clear()
        self.current_partial = ""
        self.last_final = ""
        print("\n" + "=" * 60)
        print("Display cleared")
        print("=" * 60 + "\n")
    
    def show_status(self, language: str, is_listening: bool):
        """
        Show current status
        
        Args:
            language: Current language
            is_listening: Whether system is listening
        """
        lang_name = "English" if language == "en" else "Indonesian"
        status = "🎤 LISTENING" if is_listening else "⏸️  PAUSED"
        print(f"\n{'=' * 60}")
        print(f"{status} | Language: {lang_name} [{language.upper()}]")
        print(f"{'=' * 60}\n")
    
    def get_recent_text(self, num_entries: int = 5) -> List[str]:
        """
        Get recent transcription entries
        
        Args:
            num_entries: Number of recent entries to return
            
        Returns:
            List of recent text entries
        """
        recent = list(self.text_buffer)[-num_entries:]
        return [entry["text"] for entry in recent]
    
    def export_history(self, filepath: str):
        """
        Export transcription history to file
        
        Args:
            filepath: Path to save file
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=== Transcription History ===\n\n")
                for entry in self.text_buffer:
                    f.write(f"[{entry['timestamp']}] ({entry['language'].upper()})\n")
                    f.write(f"{entry['text']}\n\n")
            print(f"✓ History exported to {filepath}")
        except Exception as e:
            print(f"✗ Error exporting history: {e}")
    
    def format_for_ar_display(self) -> str:
        """
        Format text for AR display with special formatting
        
        Returns:
            str: Formatted text suitable for AR display
        """
        lines = self.get_display_lines()
        
        # For AR display, we might want different formatting
        # Add visual separators, highlight partial results, etc.
        formatted_lines = []
        
        for line in lines:
            if line.startswith("..."):
                # Partial result - could be styled differently
                formatted_lines.append(f"  {line}")
            else:
                formatted_lines.append(f"  {line}")
        
        return "\n".join(formatted_lines)


if __name__ == "__main__":
    # Test display module
    print("Testing Transcription Display...\n")
    
    display = TranscriptionDisplay(max_lines=5, max_chars_per_line=40)
    
    # Simulate recognition results
    test_results = [
        ("Hello, how are you doing today?", "en", 45.2),
        ("I am testing the speech recognition system", "en", 52.1),
        ("Selamat pagi, apa kabar?", "id", 38.5),
        ("Saya sedang menguji sistem pengenalan suara", "id", 61.3),
    ]
    
    print("Simulating recognition results:\n")
    
    for text, lang, latency in test_results:
        # Simulate partial
        words = text.split()
        for i in range(1, len(words)):
            partial = " ".join(words[:i])
            display.add_partial_text(partial, lang, latency)
            time.sleep(0.1)
        
        # Add final
        display.add_final_text(text, lang, latency)
        time.sleep(0.5)
    
    # Test AR display format
    print("\n" + "=" * 60)
    print("AR Display Format:")
    print("=" * 60)
    print(display.format_for_ar_display())
    
    # Test getting recent text
    print("\n" + "=" * 60)
    print("Recent Text:")
    print("=" * 60)
    for text in display.get_recent_text(3):
        print(f"  - {text}")
    
    print("\n✓ Display module test completed")
