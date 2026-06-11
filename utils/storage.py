import json, os, tempfile
from models import User, Project, Task

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "local.json")


def _read_raw() -> dict:
    # Read and parse local.json, returning the raw dict.
    # Raises FileNotFoundError or json.JSONDecodeError for the caller to handle.
    with open(DB_FILE) as f:
        return json.load(f)


def _sync_counters(users, projects):
    # Sync each class ID counter to the highest loaded ID to prevent collisions
    if users:
        User._id_counter = max(u.id for u in users)
    if projects:
        Project._id_counter = max(p.id for p in projects)
        all_tasks = [t for p in projects for t in p.tasks]
        if all_tasks:
            Task._id_counter = max(t.id for t in all_tasks)


def load() -> dict:
    # Load and deserialise all records from local.json.
    # Returns empty data on first run, malformed JSON, or structural errors.
    try:
        raw = _read_raw()
        users    = [User.from_dict(u) for u in raw.get("users", [])]
        projects = [Project.from_dict(p) for p in raw.get("projects", [])]
        _sync_counters(users, projects)
        return {"users": users, "projects": projects}
    except FileNotFoundError:
        return {"users": [], "projects": []}
    except json.JSONDecodeError:
        print("Warning: local.json is malformed. Starting with empty data.")
        return {"users": [], "projects": []}
    except (KeyError, TypeError) as e:
        print(f"Warning: Data format error — {e}. Starting with empty data.")
        return {"users": [], "projects": []}


def save(db) -> None:
    # Serialise db and write atomically to local.json via a temp file.
    # Prevents data corruption if a write is interrupted mid-way.
    try:
        os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
        data = {
            "users":    [u.to_dict() for u in db["users"]],
            "projects": [p.to_dict() for p in db["projects"]],
        }
        dir_name = os.path.dirname(DB_FILE)
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, suffix=".tmp") as tmp:
            json.dump(data, tmp, indent=2)
            tmp_path = tmp.name
        os.replace(tmp_path, DB_FILE)  # Atomic — replaces only after successful write
    except OSError as e:
        print(f"Error: Could not save data — {e}")
