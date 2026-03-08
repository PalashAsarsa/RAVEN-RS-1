import pyautogui
import pytesseract
import cv2
import numpy as np
import time

# Set path to tesseract.exe (change this if yours is installed elsewhere)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

BUTTON_TEXTS = ['Next', 'Install', 'Finish', 'OK', 'Yes', 'Agree']

def click_text_button(targets=BUTTON_TEXTS, debug=False):
    screenshot = pyautogui.screenshot()
    screenshot_np = np.array(screenshot)
    img = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)

    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

    for i, word in enumerate(data['text']):
        if word.strip() in targets:
            x = data['left'][i]
            y = data['top'][i]
            w = data['width'][i]
            h = data['height'][i]
            center_x = x + w // 2
            center_y = y + h // 2

            if debug:
                print(f"[DEBUG] Clicking '{word}' at ({center_x}, {center_y})")

            pyautogui.moveTo(center_x, center_y, duration=0.3)
            pyautogui.click()
            time.sleep(1)
            return True

    if debug:
        print("[DEBUG] No clickable button found.")
    return False
