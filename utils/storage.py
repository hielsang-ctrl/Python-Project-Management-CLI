import json, os
from models import User, Project, Task

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "local.json")

def load():
    if not os.path.exists(DB_FILE):
        return {"users": [], "projects": []}
    with open(DB_FILE) as f:
        raw = json.load(f)
    users = [User(**u) for u in raw.get("users", [])]
    projects = []
    for p in raw.get("projects", []):
        tasks = []
        for t in p.get("tasks", []):
            if "assigned_to_id" not in t and "assigned_to" in t:
                assigned = next((u.id for u in users if u.name == t["assigned_to"]), 0)
                t = {**t, "assigned_to_id": assigned}
                del t["assigned_to"]
            tasks.append(Task(**t))
        projects.append(Project(
            id=p["id"], title=p["title"], description=p["description"],
            due_date=p["due_date"], owner_id=p["owner_id"], tasks=tasks
        ))
    return {"users": users, "projects": projects}

def save(db):
    with open(DB_FILE, "w") as f:
        json.dump(
            {
                "users": [u.__dict__ for u in db["users"]],
                "projects": [
                    {**p.__dict__, "tasks": [t.__dict__ for t in p.tasks]}
                    for p in db["projects"]
                ],
            },
            f, indent=2
        )

def next_id(items):
    return max((i.id for i in items), default=0) + 1
