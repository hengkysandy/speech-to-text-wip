# Troubleshooting Guide

Common issues and solutions for the Speech-to-Text system on Raspberry Pi.

## Table of Contents
1. [Installation Issues](#installation-issues)
2. [Audio Problems](#audio-problems)
3. [Recognition Issues](#recognition-issues)
4. [Performance Problems](#performance-problems)
5. [Display Issues](#display-issues)
6. [System Issues](#system-issues)

---

## Installation Issues

### ❌ "Python version too old"

**Problem**: Python 3.9+ required

**Solution**:
```bash
# Check version
python3 --version

# Install Python 3.9+ on Raspberry Pi OS
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv python3.11-dev

# Use specific version
python3.11 -m venv venv
```

### ❌ "portaudio19-dev not found"

**Problem**: Missing audio development libraries

**Solution**:
```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev libasound2-dev
```

### ❌ "pip install fails with compilation errors"

**Problem**: Missing build dependencies

**Solution**:
```bash
sudo apt-get install -y build-essential python3-dev
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### ❌ "Models not downloading"

**Problem**: Network issues or disk space

**Solution**:
```bash
# Check disk space
df -h

# Check internet connection
ping -c 3 alphacephei.com

# Manual download
cd models
wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
unzip vosk-model-small-en-us-0.15.zip
```

---

## Audio Problems

### ❌ "No audio input detected"

**Problem**: Microphone not recognized

**Solution**:
```bash
# List audio devices
arecord -l

# Test microphone
arecord -d 5 -f cd test.wav
aplay test.wav

# Check PyAudio devices
python3 << 'EOF'
import pyaudio
p = pyaudio.PyAudio()
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info['maxInputChannels'] > 0:
        print(f"[{i}] {info['name']}")
EOF

# Use specific device
python src/main.py --device 1
```

### ❌ "Audio input is too quiet"

**Problem**: Low microphone gain

**Solution**:
```bash
# Install alsamixer
sudo apt-get install alsa-utils

# Adjust levels
alsamixer
# Press F4 for capture devices
# Use arrow keys to adjust gain
# Press ESC to exit

# Save settings
sudo alsactl store
```

### ❌ "Audio crackling or dropouts"

**Problem**: USB power issues or buffer underruns

**Solution**:
```bash
# 1. Increase USB current limit
sudo nano /boot/config.txt
# Add: max_usb_current=1

# 2. Increase audio buffer size in src/config.py
AUDIO_CONFIG = {
    "chunk_size": 8000,  # Increase from 4000
    "buffer_size": 16000,  # Increase from 8000
}

# 3. Use powered USB hub for microphone
# 4. Use better quality power supply (5V 3A+)
```

### ❌ "PyAudio error: Invalid number of channels"

**Problem**: Trying to use stereo on mono-only device

**Solution**:
```python
# In src/config.py
AUDIO_CONFIG = {
    "channels": 1,  # Ensure mono
}
```

### ❌ "Permission denied when accessing audio"

**Problem**: User not in audio group

**Solution**:
```bash
# Add user to audio group
sudo usermod -a -G audio $USER

# Log out and log back in
# Or restart
sudo reboot
```

---

## Recognition Issues

### ❌ "No text appearing"

**Problem**: Model not loaded or audio not reaching STT

**Solution**:
```bash
# 1. Check models exist
ls -la models/

# 2. Run model downloader if missing
python src/model_downloader.py

# 3. Test with verbose output
python src/main.py --preload

# 4. Check microphone is working
python src/audio_capture.py
```

### ❌ "Poor recognition accuracy"

**Problem**: Model limitations or audio quality

**Solution**:
1. **Improve microphone positioning** (15-30cm from mouth)
2. **Reduce background noise**
3. **Speak clearly and at moderate pace**
4. **Use larger models** (edit src/config.py):
```python
VOSK_MODELS = {
    "en": {
        "name": "vosk-model-en-us-0.22",  # Larger model
        "url": "https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip",
        "size_mb": 1800,
    }
}
```
5. **Check audio levels** - not too quiet, not clipping

### ❌ "Recognition too slow"

**Problem**: Model too large or system overloaded

**Solution**:
```bash
# 1. Use small models (current default)
# 2. Close other applications
# 3. Check CPU temperature
vcgencmd measure_temp

# If overheating:
# - Add heatsink or fan
# - Improve ventilation

# 4. Reduce CPU load
# In src/config.py:
DISPLAY_CONFIG = {
    "show_partial": False,  # Disable partial results
}
```

### ❌ "Wrong language detected"

**Problem**: Wrong model loaded

**Solution**:
```bash
# Press 'l' to switch language while running
# Or start with specific language:
python src/main.py --language id  # Indonesian
python src/main.py --language en  # English
```

### ❌ "Model failed to load"

**Problem**: Corrupted model or insufficient memory

**Solution**:
```bash
# 1. Re-download model
rm -rf models/vosk-model-*
python src/model_downloader.py

# 2. Check available memory
free -h

# 3. Close other applications
# 4. Restart Raspberry Pi
sudo reboot
```

---

## Performance Problems

### ❌ "High CPU usage (>90%)"

**Problem**: System overloaded

**Solution**:
```bash
# 1. Check what's using CPU
htop  # Press F10 to quit

# 2. Increase chunk size (reduces frequency of processing)
# In src/config.py:
AUDIO_CONFIG = {
    "chunk_size": 8000,  # Increase from 4000
}

# 3. Use only one language model at a time
# Don't use --preload flag

# 4. Overclock Raspberry Pi (advanced)
sudo nano /boot/config.txt
# Add: over_voltage=6
#      arm_freq=2400
```

### ❌ "High memory usage"

**Problem**: Multiple models loaded or memory leak

**Solution**:
```bash
# Check memory
free -h

# Solution 1: Don't preload models
python src/main.py  # Without --preload

# Solution 2: Use one language at a time
# Solution 3: Restart application periodically
# Solution 4: Use smaller models
```

### ❌ "System overheating"

**Problem**: Insufficient cooling

**Solution**:
1. Add heatsink to CPU
2. Install cooling fan
3. Improve case ventilation
4. Reduce CPU load:
```python
# In src/config.py
AUDIO_CONFIG = {
    "chunk_size": 8000,  # Reduce processing frequency
}
```

### ❌ "High latency (>1 second)"

**Problem**: System bottleneck

**Solution**:
```bash
# 1. Check system load
uptime

# 2. Reduce chunk size for lower latency
# In src/config.py:
AUDIO_CONFIG = {
    "chunk_size": 2000,  # Lower latency (higher CPU)
}

# 3. Close background applications
# 4. Use faster SD card (UHS-I or better)
# 5. Consider using Raspberry Pi 5 instead of older models
```

---

## Display Issues

### ❌ "No output showing"

**Problem**: Display not updating

**Solution**:
```bash
# 1. Check if text is being recognized
# Run with verbose mode
python src/main.py

# 2. Try speaking louder
# 3. Check keyboard shortcuts are working (press 'h' for help)
```

### ❌ "Partial results not showing"

**Problem**: Partial results disabled

**Solution**:
```python
# In src/config.py
DISPLAY_CONFIG = {
    "show_partial": True,  # Enable partial results
}
```

### ❌ "Text too small/large on AR display"

**Problem**: Font size needs adjustment

**Solution**:
```python
# In src/config.py
DISPLAY_CONFIG = {
    "font_size": 32,  # Adjust size
    "max_chars_per_line": 30,  # Adjust wrapping
}
```

### ❌ "OLED display not working"

**Problem**: I2C not enabled or wrong address

**Solution**:
```bash
# 1. Enable I2C
sudo raspi-config
# Interface Options → I2C → Enable

# 2. Check I2C devices
sudo apt-get install i2c-tools
sudo i2cdetect -y 1

# 3. Install display libraries
pip install adafruit-circuitpython-ssd1306 pillow

# 4. Check wiring
# SDA → GPIO 2
# SCL → GPIO 3
# VCC → 3.3V
# GND → GND
```

---

## System Issues

### ❌ "Keyboard shortcuts not working"

**Problem**: Terminal not in cbreak mode or input issues

**Solution**:
```bash
# 1. Make sure running in terminal, not IDE
# 2. Try pressing keys multiple times
# 3. Check if CTRL+C works to exit
# 4. Restart application
```

### ❌ "Application freezes"

**Problem**: Deadlock or system overload

**Solution**:
```bash
# 1. Press CTRL+C to interrupt
# 2. Check system resources
htop

# 3. Restart application
# 4. If persistent, restart Pi
sudo reboot
```

### ❌ "Import errors"

**Problem**: Missing dependencies or wrong Python path

**Solution**:
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Check which Python is being used
which python

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### ❌ "Vosk module not found"

**Problem**: Not installed or wrong environment

**Solution**:
```bash
# Activate virtual environment
source venv/bin/activate

# Install Vosk
pip install vosk

# Verify installation
python -c "import vosk; print(vosk.__version__)"
```

### ❌ "Script exits immediately"

**Problem**: Error during initialization

**Solution**:
```bash
# Run with Python directly to see errors
python src/main.py

# Check models are downloaded
ls -la models/

# Check audio devices exist
arecord -l
```

---

## Advanced Debugging

### Enable Verbose Logging

Edit `src/config.py`:
```python
PERFORMANCE_CONFIG = {
    "log_level": "DEBUG",  # Change from INFO
}
```

### Test Individual Components

```bash
# Test audio capture
python src/audio_capture.py

# Test STT engine
python src/stt_engine.py

# Test language manager  
python src/language_manager.py

# Test display
python src/display.py
```

### Monitor System Resources

```bash
# CPU temperature
watch -n 1 vcgencmd measure_temp

# System resources
htop

# Memory usage
watch -n 1 free -h

# Disk I/O
sudo iotop

# Audio levels
alsamixer
```

### Check Logs

```bash
# System logs
sudo journalctl -xe

# Audio system logs
sudo dmesg | grep -i audio

# USB device logs
sudo dmesg | grep -i usb
```

---

## Getting Help

### Before Asking for Help

1. ✅ Check this troubleshooting guide
2. ✅ Run diagnostics:
```bash
# System info
cat /etc/os-release
python3 --version
uname -a

# Hardware info
vcgencmd get_config int | grep arm_freq
vcgencmd measure_temp
free -h

# Audio devices
arecord -l
python src/audio_capture.py
```

3. ✅ Check model files exist:
```bash
ls -lh models/
```

4. ✅ Test with minimal setup:
```bash
python src/main.py --device 0
```

### Where to Get Help

- **Vosk Issues**: https://github.com/alphacep/vosk-api/issues
- **Raspberry Pi Issues**: https://forums.raspberrypi.com/
- **PyAudio Issues**: https://github.com/jleb/pyaudio/issues
- **Project Issues**: Check GitHub repository issues

### Information to Include

When reporting issues, include:
1. Raspberry Pi model and RAM
2. OS version (`cat /etc/os-release`)
3. Python version (`python3 --version`)
4. Error messages (full text)
5. Steps to reproduce
6. Audio device type (USB/I2S/etc)

---

## Common Error Messages

### "IOError: [Errno -9981] Input overflowed"

**Cause**: Audio buffer overflow
**Solution**: Increase `buffer_size` in config.py or use smaller `chunk_size`

### "OSError: [Errno -9997] Invalid sample rate"

**Cause**: Device doesn't support 16kHz
**Solution**: Try 44100 or 48000 in config, then resample

### "RuntimeError: Failed to open stream"

**Cause**: Device in use or permission denied
**Solution**: Close other audio apps, check permissions

### "MemoryError"

**Cause**: Insufficient RAM
**Solution**: Use smaller models, close other apps, use Pi with more RAM

### "KeyboardInterrupt"

**Cause**: User pressed CTRL+C
**Solution**: This is normal - clean exit

---

## Performance Optimization Checklist

- [ ] Use Raspberry Pi 5 (8GB RAM recommended)
- [ ] Use quality USB microphone or I2S MEMS mic
- [ ] Use good power supply (5V 3A minimum)
- [ ] Enable I2C and configure properly
- [ ] Use fast SD card (UHS-I or better)
- [ ] Add heatsink or cooling fan
- [ ] Close unnecessary background processes
- [ ] Use small Vosk models for best latency
- [ ] Position microphone 15-30cm from mouth
- [ ] Minimize background noise
- [ ] Keep system updated

---

**Most issues can be resolved by following this guide!**

If you encounter an issue not covered here, please document it for future users.
