import argparse
import sys
from utils.storage import load
from utils.commands import (
    add_user, list_users,
    add_project, list_projects, user_projects, search_projects,
    add_task, update_task, complete_task, list_tasks,
)


def _user_subcommands(sub):
    # Register all user-related subcommands
    p = sub.add_parser("add-user", help="Create a new user")
    p.add_argument("name",  metavar="NAME")
    p.add_argument("email", metavar="EMAIL")
    p.set_defaults(func=add_user)

    p = sub.add_parser("list-users", help="List all users")
    p.set_defaults(func=list_users)


def _project_subcommands(sub):
    # Register all project-related subcommands
    p = sub.add_parser("add-project", help="Create a project for a user")
    p.add_argument("owner_id",    metavar="USER_ID",     type=int)
    p.add_argument("due_date",    metavar="YYYY-MM-DD")
    p.add_argument("title",       metavar="TITLE")
    p.add_argument("description", metavar="DESCRIPTION")
    p.set_defaults(func=add_project)

    p = sub.add_parser("list-projects", help="List all projects")
    p.set_defaults(func=list_projects)

    p = sub.add_parser("user-projects", help="List projects owned by a user")
    p.add_argument("user_id", metavar="USER_ID", type=int)
    p.set_defaults(func=user_projects)

    p = sub.add_parser("search-projects", help="Search projects by keyword")
    p.add_argument("keyword", metavar="KEYWORD")
    p.set_defaults(func=search_projects)


def _task_subcommands(sub):
    # Register all task-related subcommands
    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("project_id",  metavar="PROJECT_ID", type=int)
    p.add_argument("assigned_to", metavar="ASSIGNED_TO")
    p.add_argument("title",       metavar="TITLE")
    p.set_defaults(func=add_task)

    p = sub.add_parser("update-task", help="Update task status")
    p.add_argument("project_id", metavar="PROJECT_ID", type=int)
    p.add_argument("task_id",    metavar="TASK_ID",    type=int)
    p.add_argument("status",     metavar="STATUS",     choices=["todo", "in_progress", "done"])
    p.set_defaults(func=update_task)

    p = sub.add_parser("complete-task", help="Mark a task as done")
    p.add_argument("project_id", metavar="PROJECT_ID", type=int)
    p.add_argument("task_id",    metavar="TASK_ID",    type=int)
    p.set_defaults(func=complete_task)

    p = sub.add_parser("list-tasks", help="List all tasks in a project")
    p.add_argument("project_id", metavar="PROJECT_ID", type=int)
    p.set_defaults(func=list_tasks)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="Project Tracker CLI — manage users, projects, and tasks.",
        epilog="Run 'python3 main.py <command> --help' for help on a specific command."
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = False

    _user_subcommands(sub)
    _project_subcommands(sub)
    _task_subcommands(sub)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    # No subcommand provided — show help instead of erroring
    if not hasattr(args, "func"):
        parser.print_help()
        return

    try:
        db = load()
        args.func(db, args)
    except ValueError as e:
        # Catches model validation errors (bad email, date, status)
        print(f"Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(0)


if __name__ == "__main__":
    main()
