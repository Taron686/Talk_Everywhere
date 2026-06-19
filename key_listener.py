import keyboard
import sys

def print_event(e):
    event_type = "Down" if e.event_type == keyboard.KEY_DOWN else "Up"
    print(f"Key: {e.name} ({event_type}) - Scan Code: {e.scan_code}")

print("Listening for keystrokes... Press ESC to quit.")

# Hook all events
keyboard.hook(print_event)

# Block until ESC is pressed
keyboard.wait('esc')
print("\nExiting...")
