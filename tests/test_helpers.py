import unittest
from models import User, Project, Task
from utils.helpers import find_user, find_project, find_task


class TestHelpers(unittest.TestCase):

    def setUp(self):
        self.user = User(1, "Alice", "alice@email.com")
        self.task = Task(1, "T", "Alice")
        self.project = Project(1, "P", "desc", "2025-01-01", 1, tasks=[self.task])
        self.db = {"users": [self.user], "projects": [self.project]}

    # ── find_user ─────────────────────────────────────────────────────────────

    def test_find_user_found(self):
        result = find_user(self.db, 1)
        self.assertEqual(result, self.user)

    def test_find_user_not_found(self):
        result = find_user(self.db, 99)
        self.assertIsNone(result)

    # ── find_project ──────────────────────────────────────────────────────────

    def test_find_project_found(self):
        result = find_project(self.db, 1)
        self.assertEqual(result, self.project)

    def test_find_project_not_found(self):
        result = find_project(self.db, 99)
        self.assertIsNone(result)

    # ── find_task ─────────────────────────────────────────────────────────────

    def test_find_task_found(self):
        result = find_task(self.project, 1)
        self.assertEqual(result, self.task)

    def test_find_task_not_found(self):
        result = find_task(self.project, 99)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
