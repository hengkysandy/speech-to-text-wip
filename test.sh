#!/bin/bash

# Quick test runner for macOS
# Makes it easy to test the system before deploying to Raspberry Pi

echo "=========================================="
echo " Speech-to-Text Quick Test (macOS)"
echo "=========================================="
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Run setup first:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Activate venv
PYTHON="$SCRIPT_DIR/venv/bin/python"

# Check Python
if [ ! -f "$PYTHON" ]; then
    echo "❌ Python not found in venv!"
    exit 1
fi

echo "✅ Using Python: $PYTHON"
echo ""

# Menu
echo "Choose test:"
echo "  1) System Test (check everything)"
echo "  2) English Demo (speech recognition)"
echo "  3) Audio Test Only"
echo "  4) List Audio Devices"
echo ""
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo ""
        echo "Running system test..."
        echo ""
        $PYTHON test_system.py
        ;;
    2)
        echo ""
        echo "=========================================="
        echo " Starting English Speech Recognition"
        echo "=========================================="
        echo ""
        echo "🎤 Speak into your microphone!"
        echo "   Press CTRL+C to stop"
        echo ""
        $PYTHON demo_en.py
        ;;
    3)
        echo ""
        echo "Testing audio capture for 5 seconds..."
        echo "Speak into your microphone!"
        echo ""
        $PYTHON src/audio_capture.py
        ;;
    4)
        echo ""
        $PYTHON -c "
import sys
sys.path.insert(0, 'src')
from audio_capture import AudioCapture
cap = AudioCapture()
cap.list_devices()
cap.audio.terminate()
        "
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo " Test Complete"
echo "=========================================="
echo ""
