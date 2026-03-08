import pyautogui
import time
import os

# 📍 Path to button images
ASSET_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

# List of all possible installer buttons to detect & click
INSTALLER_BUTTONS = [
    "accept.png",
    "next.png",
    "next_alt.png",
    "install.png",
    "ok.png",
    "finish.png",
    "finish_alt.png",
    "close.png"
]

def click_button(image_name, timeout=10, confidence=0.9):
    """
    Locate and click the button with given image.
    """
    image_path = os.path.join(ASSET_DIR, image_name)

    if not os.path.isfile(image_path):
        print(f"❌ Image not found: {image_path}")
        return False

    print(f"🔍 Looking for: {image_name}")
    start_time = time.time()

    while time.time() - start_time < timeout:
        try:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
            if location:
                pyautogui.moveTo(location, duration=0.2)
                pyautogui.click()
                print(f"🖱️ Clicked: {image_name}")
                return True
        except Exception as e:
            print(f"⚠️ Error locating {image_name}: {e}")
        time.sleep(0.5)

    print(f"⏰ Timeout: {image_name} not found.")
    return False

def auto_install(custom_steps=None, passes=3):
    """
    Tries to click through standard installer buttons in sequence.
    - custom_steps: [("next.png", 10), ...] to override standard loop
    - passes: how many times to repeat button scan (useful for multi-page installers)
    """
    steps = custom_steps or [(btn, 5) for btn in INSTALLER_BUTTONS]

    print("🤖 Starting automated installer flow...")
    for _ in range(passes):
        for image_name, timeout in steps:
            success = click_button(image_name, timeout)
            time.sleep(1)  # slight delay between attempts
