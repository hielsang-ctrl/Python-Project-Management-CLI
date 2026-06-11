from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from models import User, Project, Task
from utils.storage import save
from utils.helpers import find_user, find_project, find_task
from utils.logger import get_logger

console = Console()
log = get_logger(__name__)

STATUS_COLORS = {
    "todo":        "yellow",
    "in_progress": "blue",
    "done":        "green",
}

def _status_badge(status: str) -> str:
    color = STATUS_COLORS.get(status, "white")
    return f"[{color}]{status}[/{color}]"


# ── Users ────────────────────────────────────────────────────────────────────

def add_user(db, args):
    log.debug("add_user: name=%s email=%s", args.name, args.email)
    user = User(id=User.next_id(), name=args.name, email=args.email)
    db["users"].append(user)
    save(db)
    console.print(Panel(f"[bold green]User created[/bold green]\n{user}", expand=False))

def list_users(db, _):
    log.debug("list_users: count=%d", len(db["users"]))
    if not db["users"]:
        console.print("[yellow]No users found.[/yellow]"); return
    table = Table(box=box.ROUNDED, highlight=True)
    table.add_column("ID",    style="cyan",  justify="right")
    table.add_column("Name",  style="white")
    table.add_column("Email", style="dim")
    for u in db["users"]:
        table.add_row(str(u.id), u.name, u.email)
    console.print(table)


# ── Projects ─────────────────────────────────────────────────────────────────

def add_project(db, args):
    log.debug("add_project: owner_id=%d title=%s", args.owner_id, args.title)
    owner = find_user(db, args.owner_id)
    if not owner:
        console.print(f"[red]User {args.owner_id} not found.[/red]"); return
    project = Project(
        id=Project.next_id(), title=args.title, description=args.description,
        due_date=args.due_date, owner_id=args.owner_id
    )
    db["projects"].append(project)
    save(db)
    console.print(Panel(
        f"[bold green]Project created[/bold green]\n"
        f"[cyan][{project.id}][/cyan] {project.title}  "
        f"due=[magenta]{project.due_date}[/magenta]  owner=[white]{owner.name}[/white]\n"
        f"[dim]{project.description}[/dim]",
        expand=False
    ))

def list_projects(db, _):
    log.debug("list_projects: count=%d", len(db["projects"]))
    if not db["projects"]:
        console.print("[yellow]No projects found.[/yellow]"); return
    table = Table(box=box.ROUNDED, highlight=True)
    table.add_column("ID",          style="cyan",    justify="right")
    table.add_column("Title",       style="white")
    table.add_column("Due Date",    style="magenta")
    table.add_column("Owner",       style="green")
    table.add_column("Tasks",       justify="right")
    table.add_column("Description", style="dim")
    for p in db["projects"]:
        owner = find_user(db, p.owner_id)
        table.add_row(
            str(p.id), p.title, p.due_date,
            owner.name if owner else "?",
            str(len(p.tasks)), p.description
        )
    console.print(table)

def user_projects(db, args):
    log.debug("user_projects: user_id=%d", args.user_id)
    user = find_user(db, args.user_id)
    if not user:
        console.print(f"[red]User {args.user_id} not found.[/red]"); return
    matches = user.get_projects(db["projects"])
    if not matches:
        console.print(f"[yellow]No projects for user {args.user_id}.[/yellow]"); return
    table = Table(title=f"Projects for {user.name}", box=box.ROUNDED)
    table.add_column("ID",       style="cyan", justify="right")
    table.add_column("Title",    style="white")
    table.add_column("Due Date", style="magenta")
    table.add_column("Tasks",    justify="right")
    for p in matches:
        table.add_row(str(p.id), p.title, p.due_date, str(len(p.tasks)))
    console.print(table)

def search_projects(db, args):
    log.debug("search_projects: keyword=%s", args.keyword)
    kw = args.keyword.lower()
    matches = [p for p in db["projects"] if kw in p.title.lower() or kw in p.description.lower()]
    if not matches:
        console.print("[yellow]No matching projects.[/yellow]"); return
    table = Table(title=f'Search: "{args.keyword}"', box=box.ROUNDED)
    table.add_column("ID",       style="cyan", justify="right")
    table.add_column("Title",    style="white")
    table.add_column("Owner",    style="green")
    table.add_column("Due Date", style="magenta")
    for p in matches:
        owner = find_user(db, p.owner_id)
        table.add_row(str(p.id), p.title, owner.name if owner else "?", p.due_date)
    console.print(table)


# ── Tasks ────────────────────────────────────────────────────────────────────

def add_task(db, args):
    log.debug("add_task: project_id=%d title=%s", args.project_id, args.title)
    project = find_project(db, args.project_id)
    if not project:
        console.print(f"[red]Project {args.project_id} not found.[/red]"); return
    task = Task(id=Task.next_id(), title=args.title, assigned_to=args.assigned_to)
    project.add_task(task)
    save(db)
    console.print(Panel(
        f"[bold green]Task added[/bold green]\n"
        f"[cyan][{task.id}][/cyan] {task.title}  "
        f"status={_status_badge(task.status)}  assigned_to=[white]{task.assigned_to}[/white]",
        expand=False
    ))

def update_task(db, args):
    log.debug("update_task: project_id=%d task_id=%d status=%s", args.project_id, args.task_id, args.status)
    project = find_project(db, args.project_id)
    if not project:
        console.print(f"[red]Project {args.project_id} not found.[/red]"); return
    task = find_task(project, args.task_id)
    if not task:
        console.print(f"[red]Task {args.task_id} not found.[/red]"); return
    task.update_status(args.status)
    save(db)
    console.print(f"Task [[cyan]{task.id}[/cyan]] status → {_status_badge(task.status)}")

def complete_task(db, args):
    log.debug("complete_task: project_id=%d task_id=%d", args.project_id, args.task_id)
    project = find_project(db, args.project_id)
    if not project:
        console.print(f"[red]Project {args.project_id} not found.[/red]"); return
    task = find_task(project, args.task_id)
    if not task:
        console.print(f"[red]Task {args.task_id} not found.[/red]"); return
    task.complete()
    save(db)
    console.print(f"Task [[cyan]{task.id}[/cyan]] [bold]'{task.title}'[/bold] → {_status_badge('done')}")

def list_tasks(db, args):
    log.debug("list_tasks: project_id=%d", args.project_id)
    project = find_project(db, args.project_id)
    if not project:
        console.print(f"[red]Project {args.project_id} not found.[/red]"); return
    if not project.tasks:
        console.print("[yellow]No tasks in this project.[/yellow]"); return
    table = Table(title=f"Tasks — {project.title}", box=box.ROUNDED)
    table.add_column("ID",          style="cyan", justify="right")
    table.add_column("Title",       style="white")
    table.add_column("Status")
    table.add_column("Assigned To", style="green")
    for t in project.tasks:
        table.add_row(str(t.id), t.title, _status_badge(t.status), t.assigned_to)
    console.print(table)
