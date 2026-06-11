import re
from typing import List

VALID_STATUSES = ("todo", "in_progress", "done")


class Person:
    # Base class for any person with a name and validated email

    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email  # routed through setter

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        # Reject email if it doesn't match basic name@domain.tld format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", value):
            raise ValueError(f"Invalid email: {value!r}")
        self._email = value

    def __str__(self):
        return f"{self.name} ({self._email})"


class Task:
    # Represents a unit of work inside a Project

    _id_counter: int = 0  # Tracks the highest assigned ID to prevent collisions

    def __init__(self, id: int, title: str, assigned_to: str, status: str = "todo"):
        self.id = id
        self.title = title
        self.assigned_to = assigned_to
        self.status = status  # routed through setter
        if id > Task._id_counter:  # Sync counter when loading from JSON
            Task._id_counter = id

    @classmethod
    def next_id(cls) -> int:
        # Increment and return the next unique Task ID
        cls._id_counter += 1
        return cls._id_counter

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        # Reject any status outside the allowed values
        if value not in VALID_STATUSES:
            raise ValueError(f"Status must be one of {VALID_STATUSES}")
        self._status = value

    def complete(self):
        # Mark the task as done
        self.status = "done"

    def update_status(self, status: str):
        # Update task status via the validated setter
        self.status = status

    def is_complete(self) -> bool:
        # Return True if the task is done
        return self._status == "done"

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        # Reconstruct a Task from a JSON-loaded dictionary
        return cls(**data)

    def to_dict(self) -> dict:
        # Serialise Task to a plain dict for JSON storage
        return {"id": self.id, "title": self.title, "assigned_to": self.assigned_to, "status": self._status}

    def __str__(self):
        return f"[{self.id}] {self.title}  status={self._status}  assigned_to={self.assigned_to}"

    def __repr__(self):
        return f"Task(id={self.id}, title={self.title!r}, status={self._status!r})"


class Project:
    # Represents a project owned by a User, containing Tasks

    _id_counter: int = 0  # Tracks the highest assigned ID to prevent collisions

    def __init__(self, id: int, title: str, description: str, due_date: str, owner_id: int, tasks: List[Task] = None):
        self.id = id
        self.title = title
        self.description = description
        self.due_date = due_date  # routed through setter
        self.owner_id = owner_id
        self.tasks: List[Task] = tasks or []
        if id > Project._id_counter:  # Sync counter when loading from JSON
            Project._id_counter = id

    @classmethod
    def next_id(cls) -> int:
        # Increment and return the next unique Project ID
        cls._id_counter += 1
        return cls._id_counter

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        # Reject dates that don't follow YYYY-MM-DD format
        if not re.match(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError(f"due_date must be YYYY-MM-DD, got {value!r}")
        self._due_date = value

    def add_task(self, task: Task):
        # Append a task to this project
        self.tasks.append(task)

    def get_task(self, task_id: int) -> Task:
        # Return the task with the matching ID, or None
        return next((t for t in self.tasks if t.id == task_id), None)

    def completed_tasks(self) -> List[Task]:
        # Return all tasks with status 'done'
        return [t for t in self.tasks if t.is_complete()]

    def pending_tasks(self) -> List[Task]:
        # Return all tasks not yet done
        return [t for t in self.tasks if not t.is_complete()]

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        # Reconstruct a Project and its nested Tasks from a JSON-loaded dictionary
        tasks = [Task.from_dict(t) for t in data.pop("tasks", [])]
        return cls(**data, tasks=tasks)

    def to_dict(self) -> dict:
        # Serialise Project and all its tasks to a plain dict for JSON storage
        return {
            "id": self.id, "title": self.title, "description": self.description,
            "due_date": self._due_date, "owner_id": self.owner_id,
            "tasks": [t.to_dict() for t in self.tasks]
        }

    def __str__(self):
        return f"[{self.id}] {self.title}  due={self._due_date}  tasks={len(self.tasks)}\n       {self.description}"

    def __repr__(self):
        return f"Project(id={self.id}, title={self.title!r}, due_date={self._due_date!r})"


class User(Person):
    # Extends Person with an ID and project ownership

    _id_counter: int = 0  # Tracks the highest assigned ID to prevent collisions

    def __init__(self, id: int, name: str, email: str):
        super().__init__(name, email)  # Delegates name and email validation to Person
        self.id = id
        if id > User._id_counter:  # Sync counter when loading from JSON
            User._id_counter = id

    @classmethod
    def next_id(cls) -> int:
        # Increment and return the next unique User ID
        cls._id_counter += 1
        return cls._id_counter

    def get_projects(self, all_projects: List[Project]) -> List[Project]:
        # Return all projects owned by this user
        return [p for p in all_projects if p.owner_id == self.id]

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        # Reconstruct a User from a JSON-loaded dictionary
        return cls(**data)

    def to_dict(self) -> dict:
        # Serialise User to a plain dict for JSON storage
        return {"id": self.id, "name": self.name, "email": self._email}

    def __str__(self):
        return f"[{self.id}] {self.name}  email={self._email}"

    def __repr__(self):
        return f"User(id={self.id}, name={self.name!r}, email={self._email!r})"
