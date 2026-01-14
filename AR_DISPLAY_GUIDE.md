# AR Display Integration Guide

This guide explains how to integrate the speech-to-text system with AR/LCD displays for the wearable device.

## Display Output Architecture

The system provides text output through the `TranscriptionDisplay` class in [`src/display.py`](src/display.py).

### Current Features
- Real-time text updates
- Word wrapping for fixed-width displays
- Scrolling text buffer
- Partial and final result differentiation
- Configurable line width and number of lines

## Display Configuration

Edit [`src/config.py`](src/config.py):

```python
DISPLAY_CONFIG = {
    "max_lines": 5,              # Number of lines for AR display
    "max_chars_per_line": 40,    # Characters per line
    "scroll_enabled": True,       # Enable text scrolling
    "show_partial": True,         # Show partial recognition
    "partial_color": "gray",      # Color for partial results
    "final_color": "white",       # Color for final results
    "font_size": 24,             # Font size
}
```

## Integration Methods

### Method 1: Console Output (Current)

The system currently outputs to console for testing. See `display.py`:

```python
def _print_final(self, entry: dict):
    """Print final result to console"""
    print(f"\n{lang_flag} [{entry['timestamp']}]")
    print(f"  {entry['text']}")
```

### Method 2: GPIO Display (OLED/LCD via I2C/SPI)

For small OLED displays (e.g., SSD1306):

1. Install display library:
```bash
pip install adafruit-circuitpython-ssd1306 pillow
```

2. Modify [`src/display.py`](src/display.py):

```python
import board
import busio
from PIL import Image, ImageDraw, ImageFont
import adafruit_ssd1306

class ARDisplay:
    def __init__(self):
        # Initialize I2C
        i2c = busio.I2C(board.SCL, board.SDA)
        
        # 128x64 OLED display
        self.display = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c)
        
        # Create blank image for drawing
        self.image = Image.new("1", (self.display.width, self.display.height))
        self.draw = ImageDraw.Draw(self.image)
        self.font = ImageFont.load_default()
        
    def show_text(self, lines: list):
        """Display text on OLED"""
        self.draw.rectangle((0, 0, self.display.width, self.display.height), 
                           outline=0, fill=0)
        
        y = 0
        for line in lines[:5]:  # Show up to 5 lines
            self.draw.text((0, y), line, font=self.font, fill=255)
            y += 12
        
        self.display.image(self.image)
        self.display.show()
```

### Method 3: HDMI Display with Overlay

For transparent overlay on HDMI display:

1. Use pygame for GUI:
```bash
pip install pygame
```

2. Create overlay window:

```python
import pygame

class AROverlay:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 480))
        self.font = pygame.font.Font(None, 36)
        self.background = (0, 0, 0)  # Black background
        pygame.display.set_caption("Speech-to-Text")
        
    def update(self, lines: list):
        """Update overlay with new text"""
        self.screen.fill(self.background)
        
        y = 50
        for line in lines:
            text_surface = self.font.render(line, True, (255, 255, 255))
            self.screen.blit(text_surface, (20, y))
            y += 50
        
        pygame.display.flip()
```

### Method 4: Waveshare Display (DSI/SPI)

For Waveshare displays commonly used with Raspberry Pi:

Follow manufacturer's setup guide, then use framebuffer or pygame output.

### Method 5: AR Glasses (RealWear, Vuzix, etc.)

For commercial AR glasses:

1. Most support Android
2. Use Android app to receive text via:
   - Bluetooth
   - WiFi socket
   - USB serial

Example socket server in Python:

```python
import socket
import threading

class NetworkDisplay:
    def __init__(self, port=5555):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(('0.0.0.0', port))
        self.server.listen(1)
        self.client = None
        
    def send_text(self, text: str):
        """Send text to connected AR device"""
        if self.client:
            try:
                self.client.send(f"{text}\n".encode())
            except:
                self.client = None
```

## Recommended AR Display Hardware

### Budget Option: OLED Displays
- **SSD1306** (128x64 or 128x32)
- **SH1106** (128x64)
- **Cost**: $5-15
- **Interface**: I2C or SPI
- **Power**: Low (3.3V)

### Mid-Range: Small TFT LCD
- **ST7735** (1.8" 128x160)
- **ILI9341** (2.4" 240x320)
- **Cost**: $10-30
- **Interface**: SPI
- **Features**: Color, better readability

### Advanced: Transparent OLED
- **Adafruit Transparent OLED**
- **Waveshare Transparent Display**
- **Cost**: $50-150
- **Features**: See-through, perfect for AR

### Professional: AR Glasses
- **Vuzix Blade**: ~$800
- **RealWear HMT-1**: ~$2000
- **Epson Moverio**: ~$500
- **Features**: Full AR experience, voice control

## Wiring Example (SSD1306 OLED)

```
Raspberry Pi 5          SSD1306 OLED
GPIO 2 (SDA)    →       SDA
GPIO 3 (SCL)    →       SCL
3.3V            →       VCC
GND             →       GND
```

Enable I2C:
```bash
sudo raspi-config
# Interface Options → I2C → Enable
```

Test I2C:
```bash
sudo apt-get install i2c-tools
sudo i2cdetect -y 1
# Should show device at 0x3C or 0x3D
```

## Display Mounting Ideas

### Face-Mounted Options:
1. **Glasses frame attachment** - Mount small OLED on glasses arm
2. **Headband mount** - Adjustable headband with display in front of eye
3. **Clip-on attachment** - Clip to existing glasses
4. **Custom 3D printed frame** - Design custom mount

### Considerations:
- **Weight**: Keep under 50g for comfort
- **Battery**: Use small LiPo battery (e.g., 1000mAh)
- **Positioning**: 15-25cm from eye for focus
- **Adjustability**: Allow for different face shapes
- **Transparency**: Consider semi-transparent displays

## Power Management

For wearable operation:

1. **Battery sizing**:
   - Raspberry Pi 5: ~5-7W typical
   - Display: ~0.1-0.5W
   - Total: ~6-8W
   - 10000mAh battery: ~6-8 hours runtime

2. **Power optimization**:
```python
# In config.py
AUDIO_CONFIG = {
    "chunk_size": 4000,  # Balance latency and CPU
}

# Disable HDMI output when using GPIO display
# Add to /boot/config.txt:
# hdmi_blanking=2
```

3. **USB power delivery**:
   - Use USB-C PD power bank
   - Minimum 3A @ 5V
   - Enable USB-C power in config.txt

## Integration Code Example

Complete example modifying [`src/display.py`](src/display.py):

```python
# Add at top of file
try:
    import board
    import busio
    import adafruit_ssd1306
    from PIL import Image, ImageDraw, ImageFont
    HAS_OLED = True
except ImportError:
    HAS_OLED = False
    
class TranscriptionDisplay:
    def __init__(self):
        # ... existing code ...
        
        # Initialize OLED if available
        if HAS_OLED:
            self._init_oled()
    
    def _init_oled(self):
        """Initialize OLED display"""
        try:
            i2c = busio.I2C(board.SCL, board.SDA)
            self.oled = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c)
            self.oled_image = Image.new("1", (128, 64))
            self.oled_draw = ImageDraw.Draw(self.oled_image)
            self.oled_font = ImageFont.load_default()
            print("✓ OLED display initialized")
        except Exception as e:
            print(f"✗ OLED initialization failed: {e}")
            self.oled = None
    
    def _update_oled(self):
        """Update OLED display with current text"""
        if not hasattr(self, 'oled') or not self.oled:
            return
            
        # Clear display
        self.oled_draw.rectangle((0, 0, 128, 64), outline=0, fill=0)
        
        # Draw text lines
        y = 0
        for line in list(self.display_lines)[-5:]:
            # Truncate if too long
            display_line = line[:21]  # ~21 chars fit on 128px
            self.oled_draw.text((0, y), display_line, 
                               font=self.oled_font, fill=255)
            y += 12
        
        # Show on display
        self.oled.image(self.oled_image)
        self.oled.show()
    
    def add_final_text(self, text: str, language: str, latency_ms: float):
        # ... existing code ...
        
        # Update OLED display
        self._update_oled()
```

## Testing Display Output

Test script to verify display output:

```bash
# Create test_display.py
python << 'EOF'
from src.display import TranscriptionDisplay
import time

display = TranscriptionDisplay()

# Simulate speech recognition
test_phrases = [
    "Hello, this is a test",
    "Testing the display output",
    "How does this look on the screen?",
    "Selamat pagi",
    "Apa kabar hari ini?"
]

for phrase in test_phrases:
    display.add_final_text(phrase, "en", 50.0)
    time.sleep(2)
EOF
```

## Next Steps

1. **Choose your display hardware** based on budget and requirements
2. **Order components** and test connectivity
3. **Modify [`display.py`](src/display.py)** for your hardware
4. **Design mounting solution** (3D print or DIY)
5. **Test power consumption** and battery life
6. **Iterate on positioning** for comfort and visibility

## Resources

- [Adafruit OLED Displays](https://learn.adafruit.com/monochrome-oled-breakouts)
- [Raspberry Pi Display Options](https://www.raspberrypi.com/documentation/accessories/display.html)
- [3D Printable Wearable Mounts](https://www.thingiverse.com/search?q=glasses+mount)
- [AR Display Teardowns](https://www.youtube.com/results?search_query=ar+glasses+teardown)

---

**Ready to make it wearable! 👓**
