"""
Audio capture module for real-time speech recognition
Handles microphone input with optimized settings for Raspberry Pi
"""

import pyaudio
import numpy as np
import queue
import threading
from typing import Optional, Callable
from config import AUDIO_CONFIG


class AudioCapture:
    """
    Real-time audio capture from microphone with circular buffer
    Optimized for low-latency speech recognition
    """
    
    def __init__(self, callback: Optional[Callable] = None):
        """
        Initialize audio capture
        
        Args:
            callback: Optional callback function to process audio data
        """
        self.sample_rate = AUDIO_CONFIG["sample_rate"]
        self.channels = AUDIO_CONFIG["channels"]
        self.chunk_size = AUDIO_CONFIG["chunk_size"]
        self.format = pyaudio.paInt16
        
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.audio_queue = queue.Queue()
        self.callback = callback
        self.is_running = False
        self.capture_thread: Optional[threading.Thread] = None
        
    def list_devices(self):
        """List all available audio input devices"""
        print("\n=== Available Audio Input Devices ===")
        info = self.audio.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        
        for i in range(num_devices):
            device_info = self.audio.get_device_info_by_host_api_device_index(0, i)
            if device_info.get('maxInputChannels') > 0:
                print(f"[{i}] {device_info.get('name')}")
                print(f"    Sample Rate: {int(device_info.get('defaultSampleRate'))} Hz")
                print(f"    Input Channels: {device_info.get('maxInputChannels')}")
        print()
        
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """
        Callback function for audio stream
        
        Args:
            in_data: Raw audio data
            frame_count: Number of frames
            time_info: Timing information
            status: Stream status
            
        Returns:
            Tuple of (None, pyaudio.paContinue)
        """
        if status:
            print(f"Audio stream status: {status}")
        
        # Add audio data to queue
        self.audio_queue.put(in_data)
        
        return (None, pyaudio.paContinue)
    
    def start(self, device_index: Optional[int] = None):
        """
        Start audio capture stream
        
        Args:
            device_index: Optional device index to use (default: system default)
        """
        if self.is_running:
            print("Audio capture already running")
            return
        
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            self.is_running = True
            print(f"✓ Audio capture started (Rate: {self.sample_rate}Hz, Chunk: {self.chunk_size})")
            
            # Start processing thread if callback provided
            if self.callback:
                self.capture_thread = threading.Thread(target=self._process_audio, daemon=True)
                self.capture_thread.start()
                
        except Exception as e:
            print(f"Error starting audio capture: {e}")
            self.is_running = False
    
    def _process_audio(self):
        """Process audio data from queue with callback"""
        while self.is_running:
            try:
                audio_data = self.audio_queue.get(timeout=0.1)
                if self.callback:
                    self.callback(audio_data)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing audio: {e}")
    
    def read(self, timeout: float = 1.0) -> Optional[bytes]:
        """
        Read audio chunk from queue
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            bytes: Audio data or None if timeout
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def stop(self):
        """Stop audio capture stream"""
        self.is_running = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=1.0)
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            print("✓ Audio capture stopped")
        
        self.stream = None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()
        self.audio.terminate()
    
    def get_audio_levels(self, audio_data: bytes) -> float:
        """
        Calculate audio level (volume) from audio data
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            float: Audio level (0-100)
        """
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        volume = np.abs(audio_array).mean()
        # Normalize to 0-100 scale (assuming max is around 10000 for int16)
        return min(100, (volume / 10000) * 100)


if __name__ == "__main__":
    # Test audio capture
    print("Testing audio capture...")
    
    with AudioCapture() as capture:
        capture.list_devices()
        
        print("Starting audio capture for 5 seconds...")
        print("Speak into your microphone!")
        
        capture.start()
        
        import time
        start_time = time.time()
        
        while time.time() - start_time < 5:
            audio_data = capture.read(timeout=0.1)
            if audio_data:
                level = capture.get_audio_levels(audio_data)
                bars = int(level / 5)
                print(f"\rAudio Level: {'█' * bars}{' ' * (20 - bars)} {level:.1f}%", end="")
            time.sleep(0.05)
        
        print("\n✓ Audio capture test completed")
