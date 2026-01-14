#!/usr/bin/env python3
"""
Real-time Speech-to-Text System
Optimized for Raspberry Pi 5 (8GB RAM) with AR Display support

Supports English and Indonesian languages
Ultra-low latency (<200ms) for real-time feedback
"""

import sys
import time
import threading
import signal
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from audio_capture import AudioCapture
from stt_engine import VoskSTTEngine, STTCallback
from language_manager import LanguageManager
from display import TranscriptionDisplay
from config import KEYBOARD_SHORTCUTS, VOSK_MODELS


class SpeechToTextSystem:
    """
    Main Speech-to-Text system orchestrator
    Integrates audio capture, speech recognition, and display
    """
    
    def __init__(self):
        """Initialize the STT system"""
        self.running = False
        self.paused = False
        
        # Check if models exist
        self._check_models()
        
        # Initialize components
        print("Initializing Speech-to-Text System...")
        print("=" * 60)
        
        self.language_manager = LanguageManager()
        self.display = TranscriptionDisplay()
        self.stt_engine = VoskSTTEngine(language=self.language_manager.get_current_language())
        
        # Audio capture will be initialized when starting
        self.audio_capture: AudioCapture = None
        
        # Setup callbacks
        self.stt_callback = STTCallback(
            on_partial=self.display.add_partial_text,
            on_final=self.display.add_final_text
        )
        
        # Keyboard input thread
        self.keyboard_thread = None
        
        print("✓ System initialized")
        print("=" * 60)
    
    def _check_models(self):
        """Check if required models are downloaded"""
        missing_models = []
        for lang, info in VOSK_MODELS.items():
            if not info["path"].exists():
                missing_models.append(lang)
        
        if missing_models:
            print("\n" + "=" * 60)
            print("⚠️  MODELS NOT FOUND")
            print("=" * 60)
            print(f"Missing models: {', '.join(missing_models)}")
            print("\nPlease run the model downloader:")
            print("  python src/model_downloader.py")
            print("=" * 60 + "\n")
            sys.exit(1)
    
    def _audio_callback(self, audio_data: bytes):
        """
        Process audio data from microphone
        
        Args:
            audio_data: Raw audio bytes
        """
        if self.paused:
            return
        
        # Process with STT engine
        result = self.stt_engine.process_audio(audio_data)
        
        # Handle result through callback
        self.stt_callback.process_result(result)
    
    def _keyboard_listener(self):
        """Listen for keyboard commands"""
        import sys
        import tty
        import termios
        
        # Save terminal settings
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        
        try:
            tty.setcbreak(fd)
            
            while self.running:
                # Check if input is available
                import select
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    key = sys.stdin.read(1).lower()
                    self._handle_keypress(key)
        finally:
            # Restore terminal settings
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    def _handle_keypress(self, key: str):
        """
        Handle keyboard input
        
        Args:
            key: Pressed key
        """
        if key == KEYBOARD_SHORTCUTS["quit"]:
            print("\n\nShutting down...")
            self.stop()
        
        elif key == KEYBOARD_SHORTCUTS["switch_language"]:
            # Switch language
            old_lang = self.language_manager.get_current_language()
            new_lang = self.language_manager.toggle_language()
            
            print(f"\n{'=' * 60}")
            print(f"Switching language: {old_lang.upper()} → {new_lang.upper()}")
            print(f"{'=' * 60}")
            
            # Switch STT engine language
            self.stt_engine.set_language(new_lang)
            self.display.show_status(new_lang, not self.paused)
        
        elif key == KEYBOARD_SHORTCUTS["clear_display"]:
            self.display.clear()
        
        elif key == KEYBOARD_SHORTCUTS["toggle_vad"]:
            self.paused = not self.paused
            status = "PAUSED" if self.paused else "LISTENING"
            print(f"\n{'=' * 60}")
            print(f"Status: {status}")
            print(f"{'=' * 60}\n")
        
        elif key == 's':
            # Save transcript
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"transcript_{timestamp}.txt"
            self.display.export_history(filename)
        
        elif key == 'h':
            # Show help
            self._show_help()
    
    def _show_help(self):
        """Display keyboard shortcuts"""
        print("\n" + "=" * 60)
        print("KEYBOARD SHORTCUTS")
        print("=" * 60)
        print(f"  [{KEYBOARD_SHORTCUTS['switch_language']}] Switch language (EN ↔ ID)")
        print(f"  [{KEYBOARD_SHORTCUTS['toggle_vad']}] Pause/Resume recognition")
        print(f"  [{KEYBOARD_SHORTCUTS['clear_display']}] Clear display")
        print(f"  [s] Save transcript to file")
        print(f"  [h] Show this help")
        print(f"  [{KEYBOARD_SHORTCUTS['quit']}] Quit application")
        print("=" * 60 + "\n")
    
    def start(self, device_index=None, preload_models=False):
        """
        Start the speech-to-text system
        
        Args:
            device_index: Optional audio device index
            preload_models: Preload all language models
        """
        if self.running:
            print("System already running")
            return
        
        # Preload models if requested
        if preload_models:
            self.stt_engine.preload_all_models()
        
        # Initialize audio capture
        self.audio_capture = AudioCapture(callback=self._audio_callback)
        
        # List available audio devices
        print("\nAvailable audio devices:")
        self.audio_capture.list_devices()
        
        # Start audio capture
        print("Starting audio capture...")
        self.audio_capture.start(device_index=device_index)
        
        self.running = True
        
        # Show initial status
        self.display.show_status(
            self.language_manager.get_current_language(),
            not self.paused
        )
        
        # Show help
        self._show_help()
        
        # Start keyboard listener in separate thread
        self.keyboard_thread = threading.Thread(target=self._keyboard_listener, daemon=True)
        self.keyboard_thread.start()
        
        print("🎤 System is now listening...")
        print("Speak into your microphone!\n")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\nKeyboard interrupt received...")
            self.stop()
    
    def stop(self):
        """Stop the speech-to-text system"""
        if not self.running:
            return
        
        print("\nStopping system...")
        self.running = False
        
        # Stop audio capture
        if self.audio_capture:
            self.audio_capture.stop()
        
        # Get final result
        final_text = self.stt_engine.get_final_result()
        if final_text:
            self.display.add_final_text(
                final_text,
                self.language_manager.get_current_language(),
                0
            )
        
        print("\n" + "=" * 60)
        print("✓ System stopped")
        print("=" * 60)
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\nReceived interrupt signal...")
    sys.exit(0)


def main():
    """Main entry point"""
    # Register signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    print("\n" + "=" * 60)
    print("  REAL-TIME SPEECH-TO-TEXT SYSTEM")
    print("  Raspberry Pi 5 | English & Indonesian")
    print("  AR Display Ready")
    print("=" * 60 + "\n")
    
    # Parse command line arguments
    import argparse
    parser = argparse.ArgumentParser(description="Real-time Speech-to-Text System")
    parser.add_argument(
        "--device",
        type=int,
        default=None,
        help="Audio input device index"
    )
    parser.add_argument(
        "--preload",
        action="store_true",
        help="Preload all language models for faster switching"
    )
    parser.add_argument(
        "--language",
        choices=["en", "id"],
        default="en",
        help="Initial language (en=English, id=Indonesian)"
    )
    
    args = parser.parse_args()
    
    # Create and start system
    with SpeechToTextSystem() as system:
        # Set initial language if specified
        if args.language != "en":
            system.language_manager.set_language(args.language)
            system.stt_engine.set_language(args.language)
        
        # Start the system
        system.start(
            device_index=args.device,
            preload_models=args.preload
        )


if __name__ == "__main__":
    main()
