import json
from pathlib import Path

_STATE_FILE = Path(__file__).parent / "processed_emails.json"


def load() -> dict:
    if _STATE_FILE.exists():
        with open(_STATE_FILE) as f:
            return json.load(f)
    return {}


def save(state: dict):
    with open(_STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def is_seen(state: dict, folder: str, uid: str) -> bool:
    return uid in state.get(folder, [])


def mark_seen(state: dict, folder: str, uid: str):
    state.setdefault(folder, [])
    if uid not in state[folder]:
        state[folder].append(uid)
