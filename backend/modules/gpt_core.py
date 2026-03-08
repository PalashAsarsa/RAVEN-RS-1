import os
from dotenv import load_dotenv
from openai import OpenAI
from modules.actions import execute_command

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    organization=os.getenv("OPENAI_ORG_ID"),
    project=os.getenv("OPENAI_PROJECT_ID")
)

# 🔍 Predefined fallback responses to detect command failures
IGNORED_RESPONSES = [
    "sorry", "couldn't understand", "not sure", "don't know how"
]

def is_generic_failure(text: str) -> bool:
    return any(fragment in text.lower() for fragment in IGNORED_RESPONSES)

def process_command(prompt: str) -> str:
    if not prompt or not prompt.strip():
        return "❌ Empty prompt received."

    # Step 1: Try rule-based command execution
    execution_response = execute_command(prompt.strip())
    if not is_generic_failure(execution_response):
        print(f"✅ Executed Command: {execution_response}")
        return execution_response

    # Step 2: Fallback to GPT-4
    try:
        # Inject dynamic variety for jokes
        if "joke" in prompt.lower():
            prompt += " Make it a different one than before. Be original, short, and witty."

        print(f"\n🔹 Sending prompt to GPT: {prompt}")
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are RAVEN, a clever and useful AI created by Palash Asarsa. Always respond intelligently, and when asked to tell a joke, make it unique and unexpected every time."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.9
        )

        output = response.choices[0].message.content.strip()
        print(f"✅ GPT Response: {output}")
        return output

    except Exception as e:
        print(f"❌ GPT Error: {str(e)}")
        return "⚠️ GPT is currently unavailable. Please try again later."
