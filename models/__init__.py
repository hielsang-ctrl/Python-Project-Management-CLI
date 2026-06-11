from dataclasses import dataclass, field
from typing import List, Literal

@dataclass
class Task:
    id: int
    title: str
    assigned_to_id: int
    status: Literal["todo", "in_progress", "done"] = "todo"

@dataclass
class Project:
    id: int
    title: str
    description: str
    due_date: str
    owner_id: int
    tasks: List[Task] = field(default_factory=list)

@dataclass
class User:
    id: int
    name: str
    email: str
