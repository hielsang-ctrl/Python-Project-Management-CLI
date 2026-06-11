from utils.logger import get_logger

log = get_logger(__name__)


def find_user(db, user_id: int):
    # Return the User matching user_id, or None. Logs if not found.
    user = next((u for u in db["users"] if u.id == user_id), None)
    if not user:
        log.debug("find_user: user_id=%d not found", user_id)
    return user


def find_project(db, project_id: int):
    # Return the Project matching project_id, or None. Logs if not found.
    project = next((p for p in db["projects"] if p.id == project_id), None)
    if not project:
        log.debug("find_project: project_id=%d not found", project_id)
    return project


def find_task(project, task_id: int):
    # Return the Task matching task_id inside the given project, or None. Logs if not found.
    task = project.get_task(task_id)
    if not task:
        log.debug("find_task: task_id=%d not found in project %d", task_id, project.id)
    return task
