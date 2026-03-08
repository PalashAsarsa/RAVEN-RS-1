import os
import json
import subprocess
from modules.memory import remember_app

# 🔧 Path to apps.json relative to /modules/
REGISTRY_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'apps.json')

def load_apps():
    try:
        if not os.path.exists(REGISTRY_PATH):
            return {}
        with open(REGISTRY_PATH, "r") as file:
            return json.load(file)
    except Exception as e:
        print(f"❌ Error loading app registry: {e}")
        return {}

def save_apps(apps):
    try:
        with open(REGISTRY_PATH, "w") as file:
            json.dump(apps, file, indent=4)
    except Exception as e:
        print(f"❌ Error saving app registry: {e}")

def get_app_path(app_name):
    apps = load_apps()
    return apps.get(app_name.lower())

def register_app(app_name, path):
    if not os.path.isfile(path):
        print(f"❌ Provided path does not exist: {path}")
        return
    apps = load_apps()
    apps[app_name.lower()] = path
    save_apps(apps)
    print(f"🧠 Registered {app_name} → {path}")

# 🔍 Auto-scan system for installed app and remember it
def try_remember_installed_app(app_name):
    app_name_lower = app_name.lower()
    common_dirs = [
        "C:\\Program Files",
        "C:\\Program Files (x86)"
    ]

    print(f"🔎 Scanning system for '{app_name}'...")
    for directory in common_dirs:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith(".exe") and app_name_lower in file.lower():
                    full_path = os.path.join(root, file)

                    # Optionally validate if it's launchable (optional step)
                    if os.access(full_path, os.X_OK):
                        remember_app(app_name, full_path)
                        register_app(app_name, full_path)
                        print(f"✅ Found and registered: {full_path}")
                        return full_path

    print(f"❌ Could not locate installed .exe for '{app_name}'")
    return None
