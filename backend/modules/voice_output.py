import os
import tempfile
import requests
from playsound import playsound
from dotenv import load_dotenv

# Load API keys
load_dotenv()
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = "EXAVITQu4vr4xnSDxMaL"  # Alice voice

def speak(text):
    text = text.strip()
    if not text:
        print("⚠️ speak() called with empty or whitespace text.")
        return

    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
        headers = {
            "accept": "audio/mpeg",
            "xi-api-key": ELEVENLABS_API_KEY,
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.7
            }
        }

        response = requests.post(url, json=payload, headers=headers, timeout=15)
        response.raise_for_status()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(response.content)
            temp_path = temp_file.name

        try:
            playsound(temp_path)
        except Exception as play_err:
            print(f"❌ Playback error: {play_err}")
        finally:
            try:
                os.remove(temp_path)
            except Exception as del_err:
                print(f"⚠️ Could not delete temp file: {del_err}")

    except requests.exceptions.RequestException as req_err:
        print(f"❌ Request failed: {req_err}")
    except Exception as e:
        print(f"❌ speak() failed: {e}")
