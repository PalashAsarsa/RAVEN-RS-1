# backend/modules/ocr_click.py
import time
from typing import List, Optional, Tuple, Dict
from rapidfuzz import fuzz
from .vision import screenshot, ocr_with_boxes
import pyautogui

pyautogui.FAILSAFE = True

def find_best_match(
    targets: List[str],
    region: Optional[Tuple[int,int,int,int]] = None,
    min_score: int = 70,
    timeout: float = 8.0
) -> Optional[Dict]:
    """
    Returns {score, text, bbox} for the best fuzzy match on screen within timeout.
    """
    end = time.time() + timeout
    targets = [t.strip().lower() for t in targets if t.strip()]
    if not targets:
        raise ValueError("No targets provided")

    while time.time() < end:
        img = screenshot(region)
        items = ocr_with_boxes(img)
        best = None
        for it in items:
            txt = it["text"].strip().lower()
            if not txt:
                continue
            if it.get("conf", 0) < 35:
                continue
            for tgt in targets:
                score = fuzz.token_set_ratio(txt, tgt)
                if best is None or score > best["score"]:
                    best = {"score": score, "text": it["text"], "bbox": it["bbox"]}
        if best and best["score"] >= min_score:
            return best
        time.sleep(0.25)
    return None

def hover_best_match(
    targets: List[str],
    region: Optional[Tuple[int,int,int,int]] = None,
    min_score: int = 70,
    timeout: float = 8.0
) -> bool:
    """Moves mouse to center of best match."""
    best = find_best_match(targets, region=region, min_score=min_score, timeout=timeout)
    if not best:
        return False

    x, y, w, h = best["bbox"]
    if region is not None:
        x += region[0]
        y += region[1]
    cx, cy = x + w // 2, y + h // 2
    pyautogui.moveTo(cx, cy, duration=0.07)
    return True

def click_best_match(
    targets: List[str],
    region: Optional[Tuple[int,int,int,int]] = None,
    min_score: int = 70,
    timeout: float = 8.0,
    click_delay: float = 0.1
) -> bool:
    """Clicks the center of best match."""
    best = find_best_match(targets, region=region, min_score=min_score, timeout=timeout)
    if not best:
        return False

    x, y, w, h = best["bbox"]
    if region is not None:
        x += region[0]
        y += region[1]
    cx, cy = x + w // 2, y + h // 2
    pyautogui.moveTo(cx, cy, duration=0.07)
    time.sleep(click_delay)
    pyautogui.click()
    return True
