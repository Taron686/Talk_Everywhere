import customtkinter as ctk
import threading
import queue
import time
import sys
import os

import keyboard

# Add project root to sys.path if needed
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.widget import FloatingWidget
from audio.recorder import AudioRecorder
from transcription.engine import TranscriptionEngine
from processing.cleaner import TextProcessor
from injection.typer import TextInjector

class TalkEverywhereApp:
    def __init__(self):
        # Initialize components
        self.recorder = AudioRecorder()
        
        # Pass recorder to widget so it can visualize amplitude
        # Scaled down size as requested
        self.widget = FloatingWidget(recorder_ref=self.recorder, width=100, height=30)
        
        # Connect UI events
        # The widget handles clicks internally to trigger toggle, but we need to bind strictly
        # We override the widget's 'toggle_recording' method to call our app logic
        self.widget.toggle_recording = self.toggle_recording
        
        self.widget.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.transcriber = TranscriptionEngine(model_size="base")
        self.processor = TextProcessor()
        self.injector = TextInjector()
        
        # Global Hotkey (German Layout: Ctrl+Left Windows+R)
        try:
            keyboard.add_hotkey('strg+linke windows+r', lambda: self.widget.after(0, self.toggle_recording))
            print("Hotkey 'strg+linke windows+r' registered.")
        except Exception as e:
            print(f"Failed to register hotkey (German): {e}")
            try:
                # Fallback
                keyboard.add_hotkey('ctrl+win+r', lambda: self.widget.after(0, self.toggle_recording))
                print("Fallback Hotkey 'ctrl+win+r' registered.")
            except Exception as e2:
                print(f"Failed to register fallback hotkey: {e2}")
        
        # Processing thread
        self.running = True
        self.processing_thread = threading.Thread(target=self.process_audio_loop, daemon=True)
        self.processing_thread.start()
        
    def toggle_recording(self):
        # Logic to toggle recording
        if not self.widget.is_recording:
            # Start Recording
            print("Starting recording...")
            self.recorder.start_recording()
            self.widget.set_recording_state(True)
        else:
            # Stop Recording
            print("Stopping recording...")
            self.widget.set_recording_state(False)
            audio_data = self.recorder.stop_recording()
            
            # Process audio if we have data
            if audio_data is not None and len(audio_data) > 0:
                # We can do this in a separate thread to not freeze UI, 
                # but for now synchronous is okay for short phrases
                threading.Thread(target=self.handle_audio, args=(audio_data,), daemon=True).start()
            
    def handle_audio(self, audio_data):
        try:
            # Transcribe
            print("Transcribing...")
            text = self.transcriber.transcribe(audio_data)
            print(f"Original: {text}")
            
            # Process/Clean
            final_text = self.processor.process_all(text)
            print(f"Final: {final_text}")
            
            # Inject
            if final_text:
                self.injector.insert_text(final_text)
                print("Text injected.")
                
        except Exception as e:
            print(f"Error processing audio: {e}")
        
    def process_audio_loop(self):
        while self.running:
            time.sleep(0.1)

    def on_close(self):
        self.running = False
        if self.widget.is_recording:
            self.recorder.stop_recording()
        self.widget.destroy()
        sys.exit()

    def run(self):
        try:
            self.widget.mainloop()
        except KeyboardInterrupt:
            self.on_close()

if __name__ == "__main__":
    app = TalkEverywhereApp()
    app.run()
