import unittest
import json
import os
import tempfile
from unittest.mock import patch
from models import User, Project, Task
import utils.storage as storage


class TestStorage(unittest.TestCase):

    def setUp(self):
        # Point DB_FILE to a temp file for each test
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        self.original = storage.DB_FILE
        storage.DB_FILE = self.tmp.name
        User._id_counter = 0
        Project._id_counter = 0
        Task._id_counter = 0

    def tearDown(self):
        storage.DB_FILE = self.original
        if os.path.exists(self.tmp.name):
            os.remove(self.tmp.name)

    def _write(self, data):
        with open(self.tmp.name, "w") as f:
            json.dump(data, f)

    # ── load() ────────────────────────────────────────────────────────────────

    def test_load_returns_empty_on_missing_file(self):
        os.remove(self.tmp.name)
        db = storage.load()
        self.assertEqual(db, {"users": [], "projects": []})

    def test_load_returns_empty_on_malformed_json(self):
        with open(self.tmp.name, "w") as f:
            f.write("{bad json}")
        db = storage.load()
        self.assertEqual(db, {"users": [], "projects": []})

    def test_load_returns_empty_on_missing_key(self):
        self._write({"users": [{"id": 1}]})  # missing name and email
        db = storage.load()
        self.assertEqual(db, {"users": [], "projects": []})

    def test_load_deserialises_users(self):
        self._write({"users": [{"id": 1, "name": "Alice", "email": "alice@email.com"}], "projects": []})
        db = storage.load()
        self.assertEqual(len(db["users"]), 1)
        self.assertIsInstance(db["users"][0], User)
        self.assertEqual(db["users"][0].name, "Alice")

    def test_load_deserialises_projects_with_tasks(self):
        self._write({
            "users": [],
            "projects": [{
                "id": 1, "title": "P", "description": "d",
                "due_date": "2025-01-01", "owner_id": 1,
                "tasks": [{"id": 1, "title": "T", "assigned_to": "Alice", "status": "todo"}]
            }]
        })
        db = storage.load()
        self.assertEqual(len(db["projects"]), 1)
        self.assertIsInstance(db["projects"][0], Project)
        self.assertEqual(len(db["projects"][0].tasks), 1)
        self.assertIsInstance(db["projects"][0].tasks[0], Task)

    def test_load_syncs_id_counters(self):
        self._write({
            "users": [{"id": 5, "name": "Alice", "email": "alice@email.com"}],
            "projects": [{
                "id": 3, "title": "P", "description": "d",
                "due_date": "2025-01-01", "owner_id": 5,
                "tasks": [{"id": 7, "title": "T", "assigned_to": "Alice", "status": "todo"}]
            }]
        })
        storage.load()
        self.assertEqual(User._id_counter, 5)
        self.assertEqual(Project._id_counter, 3)
        self.assertEqual(Task._id_counter, 7)

    # ── save() ────────────────────────────────────────────────────────────────

    def test_save_writes_valid_json(self):
        db = {
            "users": [User(1, "Alice", "alice@email.com")],
            "projects": []
        }
        storage.save(db)
        with open(self.tmp.name) as f:
            data = json.load(f)
        self.assertEqual(data["users"][0]["name"], "Alice")

    def test_save_and_load_roundtrip(self):
        user = User(1, "Alice", "alice@email.com")
        project = Project(1, "P", "desc", "2025-01-01", 1)
        task = Task(1, "T", "Alice", "todo")
        project.add_task(task)
        db = {"users": [user], "projects": [project]}
        storage.save(db)
        loaded = storage.load()
        self.assertEqual(loaded["users"][0].name, "Alice")
        self.assertEqual(loaded["projects"][0].title, "P")
        self.assertEqual(loaded["projects"][0].tasks[0].title, "T")

    def test_save_handles_oserror(self):
        storage.DB_FILE = "/no_permission/local.json"
        db = {"users": [], "projects": []}
        # Should not raise — OSError is caught internally
        try:
            storage.save(db)
        except OSError:
            self.fail("save() raised OSError instead of handling it")


if __name__ == "__main__":
    unittest.main()
