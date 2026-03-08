import os
from dotenv import load_dotenv
from openai import OpenAI
from modules.actions import execute_command
from modules.voice_input import listen
from modules.voice_output import speak

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    organization=os.getenv("OPENAI_ORG_ID"),
    project=os.getenv("OPENAI_PROJECT_ID")
)

def gpt_fallback(prompt):
    try:
        print(f"🔹 Sending to GPT: {prompt}")
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are RAVEN, an AI assistant created by Palash Asarsa. Reply clearly, concisely, and intelligently."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ GPT error: {str(e)}"

def process_command(prompt: str) -> str:
    if not prompt or not isinstance(prompt, str):
        return "❌ I didn’t catch that."

    # Step 1: Try command execution
    result = execute_command(prompt)
    
    # Step 2: If intent wasn't handled, let GPT handle it
    if result.startswith("⚠️ No matching intent"):
        return gpt_fallback(prompt)
    
    return result

if __name__ == "__main__":
    while True:
        query = listen()
        if not query:
            print("⚠️ Could not understand audio.")
            continue

        result = process_command(query)
        print(f"🧠 RAVEN: {result}")
        speak(result)
