import json
from config import STATE_FILE


def load_state():
    if not STATE_FILE.exists():
        return {"processed_ids": []}

    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"processed_ids": []}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def is_processed(state, message_id):
    return message_id in set(state.get("processed_ids", []))


def mark_processed(state, message_id):
    state.setdefault("processed_ids", []).append(message_id)
