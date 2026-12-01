import json
import os

ACTIVE_EVENT_FILE = "data_evento_activo.json"

def load_active_event_id():
    if os.path.exists(ACTIVE_EVENT_FILE):
        try:
            with open(ACTIVE_EVENT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("active_id", "event_1")
        except Exception:
            pass
    return "event_1"

def save_active_event_id(event_id):
    with open(ACTIVE_EVENT_FILE, "w", encoding="utf-8") as f:
        json.dump({"active_id": event_id}, f, indent=4)