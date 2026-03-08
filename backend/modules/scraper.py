import requests
from bs4 import BeautifulSoup

def scrape_from_known_sources(app_name):
    app_name = app_name.lower()

    if "winrar" in app_name:
        try:
            print("🔎 Scraping WinRAR site...")
            url = "https://www.win-rar.com/download.html"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if ".exe" in href:
                    if not href.startswith("http"):
                        return "https://www.win-rar.com" + href
                    return href
        except Exception as e:
            print("❌ Scraping WinRAR failed:", e)
            return None

    elif "7zip" in app_name or "7-zip" in app_name:
        try:
            print("🔎 Scraping 7-Zip official site...")
            url = "https://www.7-zip.org/download.html"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if href.endswith(".exe"):
                    if not href.startswith("http"):
                        return "https://www.7-zip.org/" + href.lstrip("/")
                    return href
        except Exception as e:
            print("❌ Scraping 7-Zip failed:", e)
            return None

    # Add more scrapers later
    return None
