import unittest
from argparse import Namespace
from unittest.mock import patch, MagicMock

from models import User, Project, Task
from utils import commands


def _db(users=None, projects=None):
    """Build a mock in-memory db."""
    return {"users": users or [], "projects": projects or []}

def _user(id=1, name="Alice", email="alice@email.com"):
    User._id_counter = max(User._id_counter, id)
    return User(id, name, email)

def _project(id=1, title="P", description="desc", due_date="2025-01-01", owner_id=1, tasks=None):
    Project._id_counter = max(Project._id_counter, id)
    return Project(id, title, description, due_date, owner_id, tasks or [])

def _task(id=1, title="T", assigned_to="Alice", status="todo"):
    Task._id_counter = max(Task._id_counter, id)
    return Task(id, title, assigned_to, status)


@patch("utils.commands.console")
@patch("utils.commands.save")
class TestUserCommands(unittest.TestCase):
    def setUp(self):
        User._id_counter = 0

    def test_add_user_appends_to_db(self, mock_save, mock_console):
        db = _db()
        commands.add_user(db, Namespace(name="Alice", email="alice@email.com"))
        self.assertEqual(len(db["users"]), 1)
        self.assertEqual(db["users"][0].name, "Alice")
        mock_save.assert_called_once()

    def test_add_user_invalid_email(self, mock_save, mock_console):
        db = _db()
        with self.assertRaises(ValueError):
            commands.add_user(db, Namespace(name="Alice", email="bad-email"))
        mock_save.assert_not_called()

    def test_list_users_empty(self, mock_save, mock_console):
        commands.list_users(_db(), None)
        mock_console.print.assert_called_once()
        self.assertIn("No users", mock_console.print.call_args[0][0])

    def test_list_users_prints_table(self, mock_save, mock_console):
        db = _db(users=[_user()])
        commands.list_users(db, None)
        mock_console.print.assert_called_once()


@patch("utils.commands.console")
@patch("utils.commands.save")
class TestProjectCommands(unittest.TestCase):
    def setUp(self):
        User._id_counter = 0
        Project._id_counter = 0

    def test_add_project_success(self, mock_save, mock_console):
        db = _db(users=[_user()])
        args = Namespace(owner_id=1, title="Site", description="desc", due_date="2025-06-01")
        commands.add_project(db, args)
        self.assertEqual(len(db["projects"]), 1)
        self.assertEqual(db["projects"][0].title, "Site")
        mock_save.assert_called_once()

    def test_add_project_owner_not_found(self, mock_save, mock_console):
        db = _db()
        commands.add_project(db, Namespace(owner_id=99, title="X", description="d", due_date="2025-01-01"))
        mock_save.assert_not_called()

    def test_list_projects_empty(self, mock_save, mock_console):
        commands.list_projects(_db(), None)
        self.assertIn("No projects", mock_console.print.call_args[0][0])

    def test_user_projects_filters_correctly(self, mock_save, mock_console):
        u = _user(id=1)
        p1 = _project(id=1, owner_id=1)
        p2 = _project(id=2, owner_id=2)
        db = _db(users=[u], projects=[p1, p2])
        commands.user_projects(db, Namespace(user_id=1))
        mock_console.print.assert_called_once()

    def test_user_projects_user_not_found(self, mock_save, mock_console):
        commands.user_projects(_db(), Namespace(user_id=99))
        self.assertIn("not found", mock_console.print.call_args[0][0])

    def test_search_projects_match(self, mock_save, mock_console):
        db = _db(users=[_user()], projects=[_project(title="Website Redesign", description="desc")])
        commands.search_projects(db, Namespace(keyword="website"))
        mock_console.print.assert_called_once()

    def test_search_projects_no_match(self, mock_save, mock_console):
        db = _db(projects=[_project(title="Mobile App", description="desc")])
        commands.search_projects(db, Namespace(keyword="website"))
        self.assertIn("No matching", mock_console.print.call_args[0][0])


@patch("utils.commands.console")
@patch("utils.commands.save")
class TestTaskCommands(unittest.TestCase):
    def setUp(self):
        Task._id_counter = 0
        Project._id_counter = 0

    def test_add_task_success(self, mock_save, mock_console):
        p = _project(id=1)
        db = _db(projects=[p])
        commands.add_task(db, Namespace(project_id=1, title="Design", assigned_to="Alice"))
        self.assertEqual(len(p.tasks), 1)
        self.assertEqual(p.tasks[0].title, "Design")
        mock_save.assert_called_once()

    def test_add_task_project_not_found(self, mock_save, mock_console):
        commands.add_task(_db(), Namespace(project_id=99, title="T", assigned_to="Alice"))
        mock_save.assert_not_called()

    def test_update_task_changes_status(self, mock_save, mock_console):
        t = _task(id=1)
        p = _project(id=1, tasks=[t])
        db = _db(projects=[p])
        commands.update_task(db, Namespace(project_id=1, task_id=1, status="in_progress"))
        self.assertEqual(t.status, "in_progress")
        mock_save.assert_called_once()

    def test_update_task_project_not_found(self, mock_save, mock_console):
        commands.update_task(_db(), Namespace(project_id=99, task_id=1, status="done"))
        mock_save.assert_not_called()

    def test_update_task_task_not_found(self, mock_save, mock_console):
        p = _project(id=1)
        commands.update_task(_db(projects=[p]), Namespace(project_id=1, task_id=99, status="done"))
        mock_save.assert_not_called()

    def test_complete_task_sets_done(self, mock_save, mock_console):
        t = _task(id=1)
        p = _project(id=1, tasks=[t])
        db = _db(projects=[p])
        commands.complete_task(db, Namespace(project_id=1, task_id=1))
        self.assertTrue(t.is_complete())
        mock_save.assert_called_once()

    def test_list_tasks_empty(self, mock_save, mock_console):
        p = _project(id=1)
        commands.list_tasks(_db(projects=[p]), Namespace(project_id=1))
        self.assertIn("No tasks", mock_console.print.call_args[0][0])

    def test_list_tasks_project_not_found(self, mock_save, mock_console):
        commands.list_tasks(_db(), Namespace(project_id=99))
        self.assertIn("not found", mock_console.print.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
