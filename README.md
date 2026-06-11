# Python Project Management CLI

A command-line tool to manage users, projects, and tasks. Data is persisted in `data/local.json`.

---

## Setup

```bash
git clone https://github.com/your-username/Python-Project-Management-CLI.git
cd Python-Project-Management-CLI
pip install -r requirements.txt --break-system-packages
```

> If you prefer not to use `--break-system-packages`, install inside a virtual environment:
> ```bash
> python3 -m venv venv
> source venv/bin/activate
> pip install -r requirements.txt
> ```



## CLI Commands

```bash
# Users
python3 main.py add-user <name> <email>
python3 main.py list-users

# Projects
python3 main.py add-project <user_id> <due_date> <title> <description>
python3 main.py list-projects
python3 main.py user-projects <user_id>
python3 main.py search-projects <keyword>

# Tasks
python3 main.py add-task <project_id> <assigned_to> <title>
python3 main.py update-task <project_id> <task_id> <todo|in_progress|done>
python3 main.py complete-task <project_id> <task_id>
python3 main.py list-tasks <project_id>
```

Run without arguments to print the help menu.


## Features

- User, project, and task management with rich table output
- Email and due date validation via `@property` setters
- JSON persistence with error handling for missing or malformed files
- Debug logging across all commands and lookups
- 50 unit tests covering models and CLI logic


