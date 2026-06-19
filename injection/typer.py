import pyautogui
import keyboard
import time
import pyperclip
import threading

class TextInjector:
    def __init__(self):
        # Fail-safe
        pyautogui.FAILSAFE = True
        
    def type_text(self, text):
        """
        Fallback method using keystroke simulation. 
        Note: Might fail with non-ASCII characters on some layouts.
        """
        try:
            pyautogui.write(text, interval=0.005)
        except Exception as e:
            print(f"Typing error: {e}")

    def insert_text(self, text):
        """
        Inserts text via clipboard to support all Unicode characters (emojis, umlauts, etc.)
        reliably across applications.
        """
        if not text:
            return

        def _do_paste():
            try:
                # 1. Copy new text to clipboard
                # Adding a trailing space is often helpful for dictation flow
                pyperclip.copy(text + " ")
                
                # 2. Short delay to ensure clipboard is ready
                time.sleep(0.05) 
                
                # 3. Paste (Ctrl+V)
                # We use keyboard.send because it's often more reliable for combos
                keyboard.send('ctrl+v')
                
            except Exception as e:
                print(f"Clipboard paste error: {e}")
                # Fallback to typing if clipboard fails
                self.type_text(text + " ")

        # Execute immediately
        _do_paste()
