from ddgs import DDGS
from modules.scraper import scrape_from_known_sources

def is_valid_installer_link(url):
    url = url.lower()
    return (
        (".exe" in url or ".msi" in url) and
        not any(x in url for x in [".php", ".html", ".asp", "sourceforge", "?"]) and
        url.startswith("http")
    )

def find_direct_download_link(app_name):
    query = f"{app_name} download"
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=20)
        for result in results:
            url = result.get("href", "")
            if is_valid_installer_link(url):
                return url

    print("⚠️ DDGS failed — falling back to HTML scraper.")
    return scrape_from_known_sources(app_name)

