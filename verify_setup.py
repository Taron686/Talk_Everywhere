import sys
import importlib

packages = [
    "customtkinter",
    "PIL",
    "sounddevice",
    "numpy",
    "torch",
    "whisper",
    "pyautogui", 
    "keyboard"
]

print("Verifying installation...")
all_good = True
for pkg in packages:
    try:
        importlib.import_module(pkg)
        print(f"[OK] {pkg}")
    except ImportError as e:
        print(f"[MISSING] {pkg}: {e}")
        all_good = False
    except Exception as e:
        print(f"[ERROR] {pkg}: {e}")
        all_good = False

if all_good:
    print("\nEnvironment is ready!")
else:
    print("\nSome dependencies are missing. Please check the logs.")
