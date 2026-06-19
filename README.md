# Talk Everywhere

A system-wide dictation app for Windows.

## Features
- **Floating Widget**: Always-on-top overlay.
- **Push-to-Talk / Toggle**: Click the Mic button to start/stop recording.
- **Auto-Edits**: Removes filler words ("ähm", "uhm") and formats text.
- **System Integration**: Types recognized text into the active window.

## Installation
1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   (Note: `pyaudio` might need manual installation if `pip install` fails, but `sounddevice` is used as alternative).

## Usage
1. Run `run.bat` or `python main.py`.
2. Click the **MIC** button locally on the widget to start recording.
3. **Alternatively**, press `Ctrl+Windows+R` to toggle recording without stealing focus.
4. Speak into your microphone.
5. Click **MIC** again (or press hotkey) to stop.
5. The text will be typed into the window that was active *before* you clicked the widget (or the currently focused one).
   *Note: Ensure you click back to your text editor if the widget stole focus, or use a hotkey (coming soon).*

## Configuration
- Edit `processing/cleaner.py` to add more filler words.
- Edit `transcription/engine.py` to change Whisper model size (default: "base").
