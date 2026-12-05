import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.json")
MATCH_FILE = os.path.join(DATA_DIR, "match.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")

DEFAULT_MATCH = {
    "team1": "Реал Мадрид",
    "team2": "Барселона",
    "odds": {
        "П1": 2.10,
        "X": 3.50,
        "П2": 3.20,
    },
}


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def read_json(filepath, default_data):
    ensure_data_dir()
    if not os.path.exists(filepath):
        write_json(filepath, default_data)
        return default_data
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default_data


def write_json(filepath, data):
    ensure_data_dir()
    try:
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        return True
    except OSError:
        return False


def load_users():
    return read_json(USERS_FILE, {})


def save_users(users):
    return write_json(USERS_FILE, users)


def load_match():
    data = read_json(MATCH_FILE, DEFAULT_MATCH)
    odds = data.get("odds", {})
    data["odds"] = {
        "П1": float(odds.get("П1", 2.10)),
        "X": float(odds.get("X", 3.50)),
        "П2": float(odds.get("П2", 3.20)),
    }
    return data


def save_match(match_data):
    return write_json(MATCH_FILE, match_data)


def load_history():
    return read_json(HISTORY_FILE, [])


def append_history(record):
    history = load_history()
    history.append(record)
    return write_json(HISTORY_FILE, history)