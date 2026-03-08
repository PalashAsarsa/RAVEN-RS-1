from modules.ocr_click import find_best_match

if __name__ == "__main__":
    # Use words visible on your current screen (e.g., VS Code menu)
    targets = ["File", "Edit", "View", "Run", "Terminal", "Next", "Install", "Finish"]
    result = find_best_match(targets, min_score=60, timeout=6.0)
    print("BEST:", result)
