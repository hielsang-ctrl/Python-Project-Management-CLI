from utils.storage import load
from utils.commands import (
    add_user, list_users,
    add_project, list_projects, user_projects, search_projects,
    add_task, update_task, list_tasks,
)

COMMANDS = {
    "add-user":        add_user,
    "list-users":      list_users,
    "add-project":     add_project,
    "list-projects":   list_projects,
    "user-projects":   user_projects,
    "search-projects": search_projects,
    "add-task":        add_task,
    "update-task":     update_task,
    "list-tasks":      list_tasks,
}

HELP = """
Commands:
  add-user <name> <email>
  list-users
  add-project <user_id> <due_date> <title> | <description>
  list-projects
  user-projects <user_id>
  search-projects <keyword>
  add-task <project_id> <assigned_to_user_id> <title>
  update-task <project_id> <task_id> <todo|in_progress|done>
  list-tasks <project_id>
  help | exit
"""

def main():
    db = load()
    print("Project Tracker CLI  (type 'help' for commands)")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!"); break
        if not line:
            continue
        if line in ("exit", "quit"):
            print("Bye!"); break
        if line == "help":
            print(HELP); continue
        parts = line.split()
        cmd, args = parts[0], parts[1:]
        handler = COMMANDS.get(cmd)
        if handler:
            handler(db, args)
        else:
            print(f"Unknown command '{cmd}'. Type 'help' for usage.")

if __name__ == "__main__":
    main()
