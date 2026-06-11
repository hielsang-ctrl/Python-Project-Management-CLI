import unittest
from models import Person, User, Project, Task


class TestPerson(unittest.TestCase):
    def test_valid_email(self):
        p = Person("Alice", "alice@email.com")
        self.assertEqual(p.email, "alice@email.com")

    def test_invalid_email_raises(self):
        with self.assertRaises(ValueError):
            Person("Alice", "not-an-email")

    def test_email_setter_updates(self):
        p = Person("Alice", "alice@email.com")
        p.email = "new@email.com"
        self.assertEqual(p.email, "new@email.com")

    def test_str(self):
        p = Person("Alice", "alice@email.com")
        self.assertEqual(str(p), "Alice (alice@email.com)")


class TestUser(unittest.TestCase):
    def setUp(self):
        User._id_counter = 0

    def test_inherits_person(self):
        u = User(1, "Alice", "alice@email.com")
        self.assertIsInstance(u, Person)

    def test_next_id_increments(self):
        id1 = User.next_id()
        id2 = User.next_id()
        self.assertEqual(id2, id1 + 1)

    def test_counter_syncs_on_init(self):
        User(10, "Alice", "alice@email.com")
        self.assertEqual(User._id_counter, 10)

    def test_get_projects(self):
        u = User(1, "Alice", "alice@email.com")
        p1 = Project(1, "P1", "desc", "2025-01-01", owner_id=1)
        p2 = Project(2, "P2", "desc", "2025-01-01", owner_id=2)
        self.assertEqual(u.get_projects([p1, p2]), [p1])

    def test_to_dict(self):
        u = User(1, "Alice", "alice@email.com")
        self.assertEqual(u.to_dict(), {"id": 1, "name": "Alice", "email": "alice@email.com"})

    def test_from_dict(self):
        u = User.from_dict({"id": 1, "name": "Alice", "email": "alice@email.com"})
        self.assertEqual(u.name, "Alice")

    def test_str(self):
        u = User(1, "Alice", "alice@email.com")
        self.assertIn("Alice", str(u))
        self.assertIn("alice@email.com", str(u))

    def test_repr(self):
        u = User(1, "Alice", "alice@email.com")
        self.assertIn("User(", repr(u))


class TestTask(unittest.TestCase):
    def setUp(self):
        Task._id_counter = 0

    def test_default_status(self):
        t = Task(1, "Do something", "Alice")
        self.assertEqual(t.status, "todo")

    def test_invalid_status_raises(self):
        with self.assertRaises(ValueError):
            Task(1, "Do something", "Alice", status="invalid")

    def test_update_status(self):
        t = Task(1, "Do something", "Alice")
        t.update_status("in_progress")
        self.assertEqual(t.status, "in_progress")

    def test_complete(self):
        t = Task(1, "Do something", "Alice")
        t.complete()
        self.assertTrue(t.is_complete())

    def test_is_complete_false(self):
        t = Task(1, "Do something", "Alice")
        self.assertFalse(t.is_complete())

    def test_next_id_increments(self):
        id1 = Task.next_id()
        id2 = Task.next_id()
        self.assertEqual(id2, id1 + 1)

    def test_from_dict(self):
        t = Task.from_dict({"id": 1, "title": "T", "assigned_to": "Alice", "status": "todo"})
        self.assertEqual(t.title, "T")

    def test_to_dict(self):
        t = Task(1, "T", "Alice", "done")
        self.assertEqual(t.to_dict(), {"id": 1, "title": "T", "assigned_to": "Alice", "status": "done"})

    def test_str(self):
        t = Task(1, "T", "Alice")
        self.assertIn("T", str(t))
        self.assertIn("todo", str(t))


class TestProject(unittest.TestCase):
    def setUp(self):
        Project._id_counter = 0

    def test_valid_due_date(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        self.assertEqual(p.due_date, "2025-12-01")

    def test_invalid_due_date_raises(self):
        with self.assertRaises(ValueError):
            Project(1, "P", "desc", "01-12-2025", 1)

    def test_add_task(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        t = Task(1, "T", "Alice")
        p.add_task(t)
        self.assertEqual(len(p.tasks), 1)

    def test_get_task_found(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        t = Task(1, "T", "Alice")
        p.add_task(t)
        self.assertEqual(p.get_task(1), t)

    def test_get_task_not_found(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        self.assertIsNone(p.get_task(99))

    def test_completed_tasks(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        t1 = Task(1, "T1", "Alice", "done")
        t2 = Task(2, "T2", "Bob",   "todo")
        p.add_task(t1); p.add_task(t2)
        self.assertEqual(p.completed_tasks(), [t1])

    def test_pending_tasks(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        t1 = Task(1, "T1", "Alice", "done")
        t2 = Task(2, "T2", "Bob",   "todo")
        p.add_task(t1); p.add_task(t2)
        self.assertEqual(p.pending_tasks(), [t2])

    def test_next_id_increments(self):
        id1 = Project.next_id()
        id2 = Project.next_id()
        self.assertEqual(id2, id1 + 1)

    def test_from_dict_and_to_dict_roundtrip(self):
        data = {"id": 1, "title": "P", "description": "d", "due_date": "2025-01-01", "owner_id": 1, "tasks": []}
        p = Project.from_dict(dict(data))
        self.assertEqual(p.to_dict(), data)

    def test_str(self):
        p = Project(1, "P", "desc", "2025-12-01", 1)
        self.assertIn("P", str(p))
        self.assertIn("2025-12-01", str(p))


if __name__ == "__main__":
    unittest.main()
