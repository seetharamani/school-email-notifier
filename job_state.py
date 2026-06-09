import json
from pathlib import Path

_STATE_FILE = Path(__file__).parent / "job_applications.json"

# Status priority — higher number wins when the same company appears multiple times
_PRIORITY = {"applied": 1, "rejected": 2, "interview": 3}


def load() -> dict:
    if _STATE_FILE.exists():
        with open(_STATE_FILE) as f:
            return json.load(f)
    return {"companies": {}, "seen_uids": {}}


def save(state: dict):
    with open(_STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def is_seen(state: dict, folder: str, uid: str) -> bool:
    return uid in state.get("seen_uids", {}).get(folder, [])


def mark_seen(state: dict, folder: str, uid: str):
    state.setdefault("seen_uids", {}).setdefault(folder, [])
    if uid not in state["seen_uids"][folder]:
        state["seen_uids"][folder].append(uid)


def update_company(state: dict, company: str, status: str, date: str):
    companies = state.setdefault("companies", {})
    existing_status = companies.get(company, {}).get("status", "")
    if _PRIORITY.get(status, 0) >= _PRIORITY.get(existing_status, 0):
        companies[company] = {"status": status, "updated": date}


def get_summary(state: dict) -> dict[str, list[str]]:
    companies = state.get("companies", {})
    return {
        "applied":    [c for c, v in companies.items() if v["status"] == "applied"],
        "rejected":   [c for c, v in companies.items() if v["status"] == "rejected"],
        "interviews": [c for c, v in companies.items() if v["status"] == "interview"],
    }
