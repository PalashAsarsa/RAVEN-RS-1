import json
import os


# Always resolve relative to the project root
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
memory_file = os.path.join(base_dir, "memory.json")


MEMORY_FILE = "memory.json"

# ✅ Ensure memory file exists and is valid
def _initialize_memory():
    if not os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "w") as f:
            json.dump({"apps": {}}, f)
    else:
        try:
            with open(MEMORY_FILE, "r") as f:
                json.load(f)
        except json.JSONDecodeError:
            print("⚠️ Corrupted memory.json. Resetting...")
            with open(MEMORY_FILE, "w") as f:
                json.dump({"apps": {}}, f)

_initialize_memory()

# 🔄 Load memory
def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading memory: {str(e)}")
        return {"apps": {}}

# 💾 Save memory
def save_memory(data):
    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"❌ Error saving memory: {str(e)}")

# 🧠 Store app path
def remember_app(name, path):
    if not name or not path:
        print("⚠️ Invalid app name or path.")
        return
    memory = load_memory()
    memory["apps"][name.strip().lower()] = path.strip()
    save_memory(memory)

# 📂 Retrieve app path
def get_remembered_app(name):
    if not name:
        return None
    memory = load_memory()
    return memory["apps"].get(name.strip().lower())
