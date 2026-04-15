import json
import os
import time


STATE_FILE = "runtime_state.json"


def _state_path(base_dir=None):
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, STATE_FILE)


def save_runtime_state(location_name=None, source_input=None, prompt_text=None, base_dir=None, **extra):
    existing = load_runtime_state(base_dir) or {}
    payload = dict(existing)
    if location_name is not None:
        payload["location_name"] = location_name
    if source_input is not None:
        payload["source_input"] = source_input
    if prompt_text is not None:
        payload["prompt_text"] = prompt_text
    payload.update(extra)
    payload["updated_at"] = int(time.time())
    with open(_state_path(base_dir), "w", encoding="utf-8") as file_obj:
        json.dump(payload, file_obj, ensure_ascii=False, indent=2)
    return payload


def load_runtime_state(base_dir=None):
    path = _state_path(base_dir)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as file_obj:
            return json.load(file_obj)
    except (OSError, json.JSONDecodeError):
        return None


def clear_runtime_state(base_dir=None):
    path = _state_path(base_dir)
    if os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass
