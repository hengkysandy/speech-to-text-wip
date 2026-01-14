#!/bin/bash

# Setup script for Speech-to-Text System on Raspberry Pi
# Run this script to install all dependencies and setup the system

set -e  # Exit on error

echo "======================================================================"
echo "  Speech-to-Text System Setup for Raspberry Pi"
echo "  English & Indonesian | AR Display Ready"
echo "======================================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Raspberry Pi
if [ ! -f /proc/device-tree/model ]; then
    echo -e "${YELLOW}Warning: Not running on Raspberry Pi${NC}"
    echo "This script is optimized for Raspberry Pi, but will continue..."
    echo ""
fi

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.9"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then 
    echo -e "${RED}Error: Python 3.9 or higher required${NC}"
    echo "Current version: $PYTHON_VERSION"
    exit 1
fi

echo -e "${GREEN}✓ Python version: $PYTHON_VERSION${NC}"
echo ""

# Update system
echo "======================================================================"
echo "Step 1: Updating system packages"
echo "======================================================================"
read -p "Update system packages? (recommended) [Y/n]: " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
    sudo apt-get update
    sudo apt-get upgrade -y
    echo -e "${GREEN}✓ System updated${NC}"
else
    echo "Skipped system update"
fi
echo ""

# Install system dependencies
echo "======================================================================"
echo "Step 2: Installing system dependencies"
echo "======================================================================"
echo "Installing PortAudio, ALSA, and development tools..."

sudo apt-get install -y \
    portaudio19-dev \
    python3-pyaudio \
    libasound2-dev \
    python3-pip \
    python3-venv \
    python3-dev \
    build-essential \
    git

echo -e "${GREEN}✓ System dependencies installed${NC}"
echo ""

# Create virtual environment
echo "======================================================================"
echo "Step 3: Setting up Python virtual environment"
echo "======================================================================"

if [ -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists${NC}"
    read -p "Recreate virtual environment? [y/N]: " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
        echo -e "${GREEN}✓ Virtual environment recreated${NC}"
    fi
else
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo ""

# Install Python dependencies
echo "======================================================================"
echo "Step 4: Installing Python dependencies"
echo "======================================================================"
echo "This may take a few minutes..."
echo ""

pip install -r requirements.txt

echo -e "${GREEN}✓ Python dependencies installed${NC}"
echo ""

# Create models directory
echo "======================================================================"
echo "Step 5: Setting up models directory"
echo "======================================================================"

mkdir -p models
echo -e "${GREEN}✓ Models directory created${NC}"
echo ""

# Download models
echo "======================================================================"
echo "Step 6: Downloading speech recognition models"
echo "======================================================================"
echo "This will download ~90MB of models (English + Indonesian)"
echo ""

read -p "Download models now? (required for operation) [Y/n]: " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
    python src/model_downloader.py
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Models downloaded successfully${NC}"
    else
        echo -e "${RED}✗ Model download failed${NC}"
        echo "You can download models later by running:"
        echo "  python src/model_downloader.py"
    fi
else
    echo "Skipped model download"
    echo "Download models later by running:"
    echo "  python src/model_downloader.py"
fi
echo ""

# Audio device check
echo "======================================================================"
echo "Step 7: Checking audio devices"
echo "======================================================================"

python3 << EOF
import pyaudio
p = pyaudio.PyAudio()
print("\nAvailable audio input devices:")
print("-" * 60)
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info['maxInputChannels'] > 0:
        print(f"[{i}] {info['name']}")
        print(f"    Sample Rate: {int(info['defaultSampleRate'])} Hz")
print("-" * 60)
p.terminate()
EOF

echo ""

# Test microphone
read -p "Test microphone? [y/N]: " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Recording 3 seconds of audio..."
    arecord -d 3 -f cd test_audio.wav 2>/dev/null
    echo "Playing back..."
    aplay test_audio.wav 2>/dev/null
    rm test_audio.wav
    echo -e "${GREEN}✓ Microphone test completed${NC}"
fi
echo ""

# Create desktop shortcut (optional)
echo "======================================================================"
echo "Step 8: Create desktop shortcut (optional)"
echo "======================================================================"

read -p "Create desktop shortcut? [y/N]: " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    DESKTOP_FILE="$HOME/Desktop/speech-to-text.desktop"
    PROJECT_DIR=$(pwd)
    
    cat > "$DESKTOP_FILE" << EOL
[Desktop Entry]
Name=Speech-to-Text
Comment=Real-time Speech Recognition
Exec=$PROJECT_DIR/venv/bin/python $PROJECT_DIR/src/main.py
Icon=audio-input-microphone
Terminal=true
Type=Application
Categories=AudioVideo;Audio;
EOL
    
    chmod +x "$DESKTOP_FILE"
    echo -e "${GREEN}✓ Desktop shortcut created${NC}"
fi
echo ""

# Setup complete
echo "======================================================================"
echo "  SETUP COMPLETE!"
echo "======================================================================"
echo ""
echo -e "${GREEN}✓ All components installed successfully${NC}"
echo ""
echo "To start the system:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the application: python src/main.py"
echo ""
echo "Quick start commands:"
echo "  python src/main.py              # Start with English"
echo "  python src/main.py --language id  # Start with Indonesian"
echo "  python src/main.py --preload    # Preload all models"
echo "  python src/main.py --help       # Show all options"
echo ""
echo "Keyboard shortcuts while running:"
echo "  [l] Switch language  [v] Pause/Resume  [q] Quit"
echo "  [c] Clear display    [s] Save transcript [h] Help"
echo ""
echo "Documentation: README.md"
echo "======================================================================"
echo ""

# Deactivate virtual environment
deactivate 2>/dev/null || true

echo -e "${GREEN}Setup script completed successfully!${NC}"
echo ""
