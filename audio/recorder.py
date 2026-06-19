import sounddevice as sd
import numpy as np
import threading
import queue
import time

class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = False
        self.audio_queue = queue.Queue()
        self.stream = None
        self.current_amplitude = 0.0
        
    def _callback(self, indata, frames, time, status):
        """Callback for sounddevice stream."""
        if self.recording:
            self.audio_queue.put(indata.copy())
            
            # Calculate amplitude (RMS) for visualization
            # indata is float32 [-1, 1]
            rms = np.sqrt(np.mean(indata**2))
            self.current_amplitude = float(rms)
        else:
            self.current_amplitude = 0.0

    def get_amplitude(self):
        return self.current_amplitude

    def start_recording(self):
        """Starts the recording stream."""
        if self.recording:
            return
            
        self.recording = True
        self.audio_queue = queue.Queue() # Clear queue
        self.current_amplitude = 0.0
        
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=self._callback
        )
        self.stream.start()
        print("Recording started...")

    def stop_recording(self):
        """Stops recording and returns the accumulated audio data."""
        if not self.recording:
            return None
            
        self.recording = False
        self.current_amplitude = 0.0
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        print("Recording stopped.")
        
        # Collect all chunks
        data = []
        while not self.audio_queue.empty():
            data.append(self.audio_queue.get())
            
        if not data:
            return np.array([])
            
        return np.concatenate(data, axis=0)

    def is_active(self):
        return self.recording
