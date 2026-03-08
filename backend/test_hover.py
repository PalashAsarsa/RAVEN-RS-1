from modules.ocr_click import click_best_match

if __name__ == "__main__":
    targets = ["Edit"]
    ok = click_best_match(targets, min_score=60, timeout=6.0)
    print("Clicked:", ok)
