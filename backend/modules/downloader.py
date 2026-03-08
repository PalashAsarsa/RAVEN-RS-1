import os
import time
import requests
import subprocess
from modules.search import find_direct_download_link
from modules.memory import remember_app
from modules.apps_registry import try_remember_installed_app
from modules.installer_gui import auto_install

def download_and_install(app_name):
    try:
        print(f"🔍 Searching for download link: {app_name}")
        download_link = find_direct_download_link(app_name)

        if not download_link:
            return f"❌ Couldn't find a valid download link for '{app_name}'."

        print(f"⬇️ Downloading: {download_link}")
        response = requests.get(download_link, stream=True, timeout=20)
        response.raise_for_status()

        # Build save path
        filename = f"{app_name.lower().replace(' ', '_')}_installer.exe"
        os.makedirs("raven_downloads", exist_ok=True)
        save_path = os.path.join("raven_downloads", filename)

        # Save to file
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"📦 Installer saved to: {save_path}")
        remember_app(app_name, save_path)

        # Launch installer (async)
        print("🚀 Launching installer...")
        process = subprocess.Popen(save_path, shell=True)

        # Wait for installer window to be ready (rough guess)
        time.sleep(5)
        print("🤖 Running auto installer steps...")
        auto_install()

        # Try to locate installed path (retry 5x)
        print("🔎 Searching for final installed path...")
        for _ in range(5):
            try_remember_installed_app(app_name)
            time.sleep(2)

        return f"✅ '{app_name}' downloaded and installation triggered."

    except requests.exceptions.RequestException as req_err:
        return f"❌ Network error while downloading: {str(req_err)}"
    except Exception as e:
        return f"❌ Error during download/install: {str(e)}"
