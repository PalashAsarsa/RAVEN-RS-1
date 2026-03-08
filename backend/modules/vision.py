import os
from typing import List, Dict, Optional, Tuple
import numpy as np
from PIL import Image
import pytesseract
import cv2
import mss

# Use env var if set; else try Windows default
_TESS = os.environ.get("TESSERACT_PATH", r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if os.path.exists(_TESS):
    pytesseract.pytesseract.tesseract_cmd = _TESS

_sct = mss.mss()

def screenshot(region: Optional[Tuple[int, int, int, int]] = None) -> Image.Image:
    """
    region=(left, top, width, height); None = full primary monitor.
    Returns a PIL RGB image.
    """
    if region is None:
        mon = _sct.monitors[1]  # primary monitor
        bbox = {"left": mon["left"], "top": mon["top"], "width": mon["width"], "height": mon["height"]}
    else:
        l, t, w, h = region
        bbox = {"left": l, "top": t, "width": w, "height": h}
    grab = _sct.grab(bbox)
    return Image.frombytes("RGB", grab.size, grab.rgb)

def _prep(pil_img: Image.Image) -> np.ndarray:
    """Light preprocessing to help OCR."""
    bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    thr = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 31, 5)
    return thr

def ocr_with_boxes(pil_img: Image.Image, lang: str = "eng") -> List[Dict]:
    """
    Returns list of {text, bbox(x,y,w,h), conf}
    """
    proc = _prep(pil_img)
    pil_for_ocr = Image.fromarray(proc)
    data = pytesseract.image_to_data(pil_for_ocr, lang=lang, output_type=pytesseract.Output.DICT)
    out = []
    n = len(data["text"])
    for i in range(n):
        txt = (data["text"][i] or "").strip()
        if not txt:
            continue
        try:
            conf = float(data["conf"][i])
        except:
            conf = -1.0
        x, y, w, h = int(data["left"][i]), int(data["top"][i]), int(data["width"][i]), int(data["height"][i])
        out.append({"text": txt, "bbox": (x, y, w, h), "conf": conf})
    return out

def read_screen(region: Optional[Tuple[int, int, int, int]] = None) -> List[Dict]:
    """Convenience: screenshot + OCR."""
    return ocr_with_boxes(screenshot(region))
