import os
import webbrowser
import subprocess
from tkinter import Tk, filedialog
from difflib import get_close_matches
from dotenv import load_dotenv
from openai import OpenAI

from modules.memory import remember_app
from modules.apps_registry import get_app_path, register_app
from modules.downloader import download_and_install

# NEW: OCR click/hover
from modules.ocr_click import click_best_match, hover_best_match  # <-- add this

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    organization=os.getenv("OPENAI_ORG_ID"),
    project=os.getenv("OPENAI_PROJECT_ID")
)

# ------- Configs for OCR actions -------
_OCR_MIN_SCORE = 60
_OCR_TIMEOUT   = 6.0
# --------------------------------------

def fuzzy_match(word, options, threshold=0.7):
    match = get_close_matches(word.lower(), options, n=1, cutoff=threshold)
    return match[0] if match else None

def execute_command(command):
    raw_command = command
    command = command.lower()
    words = command.split()

    # Added "click" and "hover" intents; everything else unchanged
    known_intents = [
        "open", "download", "install", "remember", "search", "run",
        "hello", "hi", "exit", "locate", "path", "where", "find", "joke",
        "click", "hover"  # <-- NEW
    ]

    matched_intent = None
    matched_index = None
    for idx, word in enumerate(words):
        intent = fuzzy_match(word, known_intents)
        if intent:
            matched_intent = intent
            matched_index = idx
            break

    if not matched_intent:
        print(f"⚠️ No matching intent found in: {raw_command}")
        return "⚠️ No matching intent found."

    print(f"🔍 Matched intent: {matched_intent}")

    # 🤖 Greetings
    if matched_intent in ["hello", "hi"]:
        return "Hello there. I'm listening."

    # ❌ Exit
    elif matched_intent == "exit":
        return "Shutting down."

    # 😂 Joke via GPT
    elif matched_intent == "joke":
        try:
            import random
            prompt = random.choice([
                "Tell me a funny joke.",
                "Make me laugh.",
                "Say a clever one-liner.",
                "Give me a tech-related joke.",
                "Tell a short, witty joke."
            ])
            print("🤖 Requesting GPT for a joke...")
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a witty assistant. Keep it brief and clever."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.95
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"❌ Couldn't fetch a joke: {e}"

    # 📥 Download & Install
    elif matched_intent in ["download", "install"]:
        try:
            app_name = " ".join(words[matched_index + 1:]).strip()
            if not app_name:
                return "❌ Tell me what to install, e.g., 'install VLC'."
            return download_and_install(app_name)
        except Exception as e:
            return f"❌ Download failed: {str(e)}"

    # 🧠 Remember custom app path
    elif matched_intent == "remember":
        try:
            app_name = " ".join(words[matched_index + 1:]).strip()
            if not app_name:
                return "❌ Tell me which app to remember, e.g., 'remember Chrome'."
            root = Tk()
            root.withdraw()
            file_path = filedialog.askopenfilename(title=f"Select {app_name} executable")
            root.destroy()
            if file_path:
                register_app(app_name, file_path)
                return f"✅ I've remembered {app_name} located at {file_path}"
            else:
                return "⚠️ No file was selected."
        except Exception as e:
            return f"❌ Failed to remember app: {str(e)}"

    # 🔎 Google search
    elif matched_intent == "search":
        query = " ".join(words[matched_index + 1:]).strip()
        if not query:
            return "❌ Tell me what to search for."
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return f"🔍 Searching Google for {query}"

    # ▶️ Run script
    elif matched_intent == "run":
        try:
            root = Tk()
            root.withdraw()
            file_path = filedialog.askopenfilename(title="Select a file to run")
            root.destroy()
            if file_path:
                subprocess.Popen(["python", file_path])
                return f"▶️ Running: {file_path}"
            else:
                return "⚠️ No file selected."
        except Exception as e:
            return f"❌ Run failed: {str(e)}"

    # 🧠 Open known app
    elif matched_intent == "open":
        try:
            app_name = " ".join(words[matched_index + 1:]).strip().lower()
            if not app_name:
                return "❌ Tell me which app to open."

            if app_name in ["youtube"]:
                webbrowser.open("https://www.youtube.com")
                return "📺 Opening YouTube"
            elif app_name in ["google"]:
                webbrowser.open("https://www.google.com")
                return "🌐 Opening Google"
            elif app_name in ["vscode", "code", "visualstudio"]:
                subprocess.Popen(["code"])
                return "📝 Opening VS Code"
            elif app_name == "discord":
                subprocess.Popen([
                    "C:\\Users\\victus\\AppData\\Local\\Discord\\Update.exe",
                    "--processStart", "Discord.exe"
                ])
                return "📞 Opening Discord"

            app_path = get_app_path(app_name)
            if app_path:
                subprocess.Popen(app_path.split())
                return f"✅ Opening {app_name}"
            else:
                return f"❌ Couldn't find {app_name} in registry."
        except Exception as e:
            return f"❌ Failed to open app: {str(e)}"

    # 🔍 Locate app path
    elif matched_intent in ["locate", "path", "where", "find"]:
        try:
            app_name = " ".join(words[matched_index + 1:]).strip().lower()
            if not app_name and words:
                app_name = words[-1]
            if not app_name:
                return "❌ Tell me which app to locate."
            app_path = get_app_path(app_name)
            if app_path:
                return f"📍 Path to {app_name.title()}: {app_path}"
            else:
                return f"❌ I don’t remember where {app_name} is."
        except Exception as e:
            return f"❌ Error while locating: {str(e)}"

    # 🖱️ NEW: Click text on screen via OCR
    elif matched_intent == "click":
        target_phrase = " ".join(words[matched_index + 1:]).strip()
        if not target_phrase:
            return "❌ Tell me what to click, e.g., 'click Install'."
        ok = click_best_match([target_phrase], min_score=_OCR_MIN_SCORE, timeout=_OCR_TIMEOUT)
        return f"✅ Clicked '{target_phrase}'" if ok else f"❌ Couldn't find '{target_phrase}' to click."

    # 🖱️ NEW: Hover text on screen via OCR (debug tool)
    elif matched_intent == "hover":
        target_phrase = " ".join(words[matched_index + 1:]).strip()
        if not target_phrase:
            return "❌ Tell me what to hover, e.g., 'hover Install'."
        ok = hover_best_match([target_phrase], min_score=_OCR_MIN_SCORE, timeout=_OCR_TIMEOUT)
        return f"✅ Hovered '{target_phrase}'" if ok else f"❌ Couldn't find '{target_phrase}' to hover."

    # Fallback
    return "❌ I don’t know how to do that yet."
