import whisper
import numpy as np
import torch
import os

class TranscriptionEngine:
    def __init__(self, model_size="base"):
        self.model_size = model_size
        self.model = None
        print(f"Initializing TranscriptionEngine with model: {model_size}")
        
    def load_model(self):
        if self.model is None:
            # Check for generic GPU availability in torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"Loading Whisper model on {device}...")
            self.model = whisper.load_model(self.model_size, device=device)
            print("Model loaded.")

    def transcribe(self, audio_data):
        """
        Transcribes numpy audio data.
        audio_data: np.array of shape (N, 1) or (N,)
        """
        if self.model is None:
            self.load_model()
            
        # Whisper expects distinct floating point audio data
        # Flatten if channels > 1 (though we record mono)
        if len(audio_data.shape) > 1:
            audio_data = audio_data.flatten()
            
        # Normalize to float32 between -1.0 and 1.0 if not already
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
            
        # If result is empty
        if len(audio_data) == 0:
            return ""

        result = self.model.transcribe(audio_data, language="de") # Default to German per prompt
        return result["text"].strip()
