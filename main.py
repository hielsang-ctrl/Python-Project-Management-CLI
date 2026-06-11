import argparse
from utils.storage import load
from utils.commands import (
    add_user, list_users,
    add_project, list_projects, user_projects, search_projects,
    add_task, update_task, complete_task, list_tasks,
)

def build_parser():
    parser = argparse.ArgumentParser(prog="tracker", description="Project Tracker CLI")
    sub = parser.add_subparsers(dest="command")
    sub.required = False

    # ── User subcommands

    p = sub.add_parser("add-user", help="Create a new user")
    p.add_argument("name")
    p.add_argument("email")
    p.set_defaults(func=add_user)

    p = sub.add_parser("list-users", help="List all users")
    p.set_defaults(func=list_users)

    # ── Project subcommands

    p = sub.add_parser("add-project", help="Create a project for a user")
    p.add_argument("owner_id", type=int)
    p.add_argument("due_date")
    p.add_argument("title")
    p.add_argument("description")
    p.set_defaults(func=add_project)

    p = sub.add_parser("list-projects", help="List all projects")
    p.set_defaults(func=list_projects)

    p = sub.add_parser("user-projects", help="List projects owned by a user")
    p.add_argument("user_id", type=int)
    p.set_defaults(func=user_projects)

    p = sub.add_parser("search-projects", help="Search projects by keyword")
    p.add_argument("keyword")
    p.set_defaults(func=search_projects)

    # ── Task subcommands 
    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("project_id", type=int)
    p.add_argument("assigned_to")
    p.add_argument("title")
    p.set_defaults(func=add_task)

    p = sub.add_parser("update-task", help="Update task status")
    p.add_argument("project_id", type=int)
    p.add_argument("task_id", type=int)
    p.add_argument("status", choices=["todo", "in_progress", "done"])
    p.set_defaults(func=update_task)

    p = sub.add_parser("complete-task", help="Mark a task as done")
    p.add_argument("project_id", type=int)
    p.add_argument("task_id", type=int)
    p.set_defaults(func=complete_task)

    p = sub.add_parser("list-tasks", help="List all tasks in a project")
    p.add_argument("project_id", type=int)
    p.set_defaults(func=list_tasks)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return
    try:
        db = load()
        args.func(db, args)
    except ValueError as e:
        print(f"Error: {e}")
    except KeyboardInterrupt:
        print("\nAborted.")

if __name__ == "__main__":
    main()
