import json, os
from models import User, Project, Task

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "local.json")


def load():
    # Read local.json and return deserialised users and projects.
    # Returns empty data on missing file, malformed JSON, or structural errors.
    try:
        with open(DB_FILE) as f:
            raw = json.load(f)
        users = [User.from_dict(u) for u in raw.get("users", [])]
        projects = [Project.from_dict(p) for p in raw.get("projects", [])]
        return {"users": users, "projects": projects}
    except FileNotFoundError:
        return {"users": [], "projects": []}
    except json.JSONDecodeError:
        print("Warning: local.json is malformed. Starting with empty data.")
        return {"users": [], "projects": []}
    except (KeyError, TypeError) as e:
        print(f"Warning: Data format error — {e}. Starting with empty data.")
        return {"users": [], "projects": []}


def save(db):
    # Serialise and write the in-memory db to local.json.
    # Creates the data/ directory if missing. Catches write errors.
    try:
        os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
        with open(DB_FILE, "w") as f:
            json.dump(
                {
                    "users": [u.to_dict() for u in db["users"]],
                    "projects": [p.to_dict() for p in db["projects"]],
                },
                f, indent=2
            )
    except OSError as e:
        print(f"Error: Could not save data — {e}")
