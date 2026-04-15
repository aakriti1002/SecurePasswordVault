"""utils/file_handler.py — Safe JSON read/write with directory creation."""
import json, os
from utils.constants import DATA_DIR

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def read_json(path: str, default=None):
    ensure_data_dir()
    if not os.path.exists(path):
        return default if default is not None else {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default if default is not None else {}

def write_json(path: str, data) -> bool:
    ensure_data_dir()
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except IOError:
        return False
