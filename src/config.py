"""
Configuration file for Speech-to-Text system
Optimized for Raspberry Pi 5 (8GB RAM)
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

# Audio settings - Optimized for low latency
AUDIO_CONFIG = {
    "sample_rate": 16000,  # 16kHz optimal for speech recognition
    "channels": 1,  # Mono
    "chunk_size": 4000,  # Samples per chunk (0.25 seconds at 16kHz)
    "format": "int16",  # 16-bit PCM
    "buffer_size": 8000,  # Buffer size for audio processing
}

# Voice Activity Detection (VAD) settings
VAD_CONFIG = {
    "enabled": True,
    "aggressiveness": 2,  # 0-3, higher = more aggressive filtering
    "frame_duration_ms": 30,  # Frame size for VAD (10, 20, or 30 ms)
    "padding_duration_ms": 300,  # Padding around speech segments
    "sample_rate": 16000,  # Must match audio sample rate
}

# Vosk model URLs and paths
VOSK_MODELS = {
    "en": {
        "name": "vosk-model-small-en-us-0.15",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "path": MODELS_DIR / "vosk-model-small-en-us-0.15",
        "size_mb": 40,
    },
    "id": {
        "name": "vosk-model-small-id-0.22",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-id-0.22.zip",
        "path": MODELS_DIR / "vosk-model-small-id-0.22",
        "size_mb": 50,
    },
}

# Language settings
DEFAULT_LANGUAGE = "en"  # Start with English
SUPPORTED_LANGUAGES = ["en", "id"]

# Display settings for AR display
DISPLAY_CONFIG = {
    "max_lines": 5,  # Number of lines to show on AR display
    "max_chars_per_line": 40,  # Characters per line for word wrapping
    "scroll_enabled": True,  # Enable scrolling text
    "show_partial": True,  # Show partial recognition results
    "partial_color": "gray",  # Color for partial results (for future AR)
    "final_color": "white",  # Color for final results
    "font_size": 24,  # Font size for AR display
}

# Performance settings
PERFORMANCE_CONFIG = {
    "show_latency": True,  # Show processing latency
    "show_cpu_usage": False,  # Show CPU usage (optional)
    "log_level": "INFO",  # Logging level
}

# Keyboard shortcuts
KEYBOARD_SHORTCUTS = {
    "switch_language": "l",  # Press 'l' to switch language
    "toggle_vad": "v",  # Press 'v' to toggle VAD
    "quit": "q",  # Press 'q' to quit
    "clear_display": "c",  # Press 'c' to clear display
}
