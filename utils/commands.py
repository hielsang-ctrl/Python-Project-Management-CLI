from models import User, Project, Task
from utils.storage import save, next_id

def add_user(db, args):
    # add-user <name> <email>
    if len(args) < 2:
        print("Usage: add-user <name> <email>"); return
    user = User(id=next_id(db["users"]), name=args[0], email=args[1])
    db["users"].append(user)
    save(db)
    print(f"User created: [{user.id}] {user.name} ({user.email})")

def list_users(db, _):
    if not db["users"]:
        print("No users found."); return
    for u in db["users"]:
        print(f"  [{u.id}] {u.name}  email={u.email}")

def add_project(db, args):
    # add-project <user_id> <due_date> <title> | <description>
    if len(args) < 4 or "|" not in args:
        print("Usage: add-project <user_id> <due_date> <title> | <description>"); return
    uid = int(args[0])
    if not any(u.id == uid for u in db["users"]):
        print(f"User {uid} not found."); return
    due_date = args[1]
    sep = args.index("|")
    title = " ".join(args[2:sep])
    description = " ".join(args[sep + 1:])
    project = Project(
        id=next_id(db["projects"]), title=title, description=description,
        due_date=due_date, owner_id=uid
    )
    db["projects"].append(project)
    save(db)
    print(f"Project created: [{project.id}] {project.title}  due={project.due_date}")

def list_projects(db, _):
    if not db["projects"]:
        print("No projects found."); return
    for p in db["projects"]:
        owner = next((u.name for u in db["users"] if u.id == p.owner_id), "?")
        print(f"  [{p.id}] {p.title}  due={p.due_date}  owner={owner}  tasks={len(p.tasks)}")
        print(f"       {p.description}")

def user_projects(db, args):
    if not args:
        print("Usage: user-projects <user_id>"); return
    uid = int(args[0])
    matches = [p for p in db["projects"] if p.owner_id == uid]
    if not matches:
        print(f"No projects for user {uid}."); return
    for p in matches:
        print(f"  [{p.id}] {p.title}  due={p.due_date}  tasks={len(p.tasks)}")

def search_projects(db, args):
    if not args:
        print("Usage: search-projects <keyword>"); return
    kw = " ".join(args).lower()
    matches = [p for p in db["projects"] if kw in p.title.lower() or kw in p.description.lower()]
    if not matches:
        print("No matching projects."); return
    for p in matches:
        owner = next((u.name for u in db["users"] if u.id == p.owner_id), "?")
        print(f"  [{p.id}] {p.title}  owner={owner}")

def add_task(db, args):
    # add-task <project_id> <assigned_to_user_id> <title>
    if len(args) < 3:
        print("Usage: add-task <project_id> <assigned_to_user_id> <title>"); return
    pid, assigned_to_id = int(args[0]), int(args[1])
    project = next((p for p in db["projects"] if p.id == pid), None)
    if not project:
        print(f"Project {pid} not found."); return
    assigned_user = next((u for u in db["users"] if u.id == assigned_to_id), None)
    if not assigned_user:
        print(f"User {assigned_to_id} not found."); return
    task = Task(id=next_id(project.tasks), title=" ".join(args[2:]), assigned_to_id=assigned_to_id)
    project.tasks.append(task)
    save(db)
    print(f"Task added: [{task.id}] {task.title}  assigned_to={assigned_user.name}")

def update_task(db, args):
    # update-task <project_id> <task_id> <status>
    if len(args) != 3:
        print("Usage: update-task <project_id> <task_id> <todo|in_progress|done>"); return
    pid, tid, status = int(args[0]), int(args[1]), args[2]
    if status not in ("todo", "in_progress", "done"):
        print("Status must be: todo, in_progress, or done"); return
    project = next((p for p in db["projects"] if p.id == pid), None)
    if not project:
        print(f"Project {pid} not found."); return
    task = next((t for t in project.tasks if t.id == tid), None)
    if not task:
        print(f"Task {tid} not found."); return
    task.status = status
    save(db)
    print(f"Task [{tid}] status updated to '{status}'")

def list_tasks(db, args):
    if not args:
        print("Usage: list-tasks <project_id>"); return
    pid = int(args[0])
    project = next((p for p in db["projects"] if p.id == pid), None)
    if not project:
        print(f"Project {pid} not found."); return
    if not project.tasks:
        print("No tasks in this project."); return
    for t in project.tasks:
        assigned_user = next((u for u in db["users"] if u.id == t.assigned_to_id), None)
        assigned_to = assigned_user.name if assigned_user else f"user:{t.assigned_to_id}"
        print(f"  [{t.id}] {t.title}  status={t.status}  assigned_to={assigned_to}")
