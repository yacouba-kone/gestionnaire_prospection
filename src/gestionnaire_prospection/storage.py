import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "candidatures.json")


def _get_data_path():
    """Return absolute path to the data file."""
    base = os.path.dirname(os.path.dirname(__file__))  # src/
    return os.path.join(base, "data", "candidatures.json")


def load_candidatures():
    """Load all candidatures from the local JSON file."""
    path = _get_data_path()
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_candidatures(candidatures):
    """Persist the list of candidatures to the local JSON file."""
    path = _get_data_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(candidatures, f, ensure_ascii=False, indent=2)