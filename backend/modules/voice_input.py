import speech_recognition as sr

def listen():
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("🎤 Listening...")
            try:
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
            except Exception as mic_error:
                print(f"❌ Mic capture error: {mic_error}")
                return None
    except Exception as setup_error:
        print(f"❌ Microphone setup failed: {setup_error}")
        return None

    try:
        query = recognizer.recognize_google(audio)
        print(f"🗣️ Recognized: {query}")
        return query.lower()
    except sr.UnknownValueError:
        print("⚠️ Could not understand audio.")
        return None
    except sr.RequestError:
        print("❌ Google Speech Recognition service is unavailable.")
        return None

