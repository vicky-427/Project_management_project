from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Project, Task, User, RoleEnum, TaskStatusEnum, PriorityEnum
from app.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard & Analytics"])


@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project_q = db.query(Project)
    task_q = db.query(Task)

    if current_user.role == RoleEnum.PROJECT_MANAGER:
        project_q = project_q.filter(Project.manager_id == current_user.id)
        task_q = task_q.join(Project).filter(Project.manager_id == current_user.id)
    elif current_user.role == RoleEnum.DEVELOPER:
        project_q = project_q.filter(Project.developers.any(User.id == current_user.id))
        task_q = task_q.filter(Task.assigned_to == current_user.id)

    total_projects = project_q.count()
    tasks = task_q.all()
    total_tasks = len(tasks)

    pending = sum(1 for t in tasks if t.status == TaskStatusEnum.PENDING)
    in_progress = sum(1 for t in tasks if t.status == TaskStatusEnum.IN_PROGRESS)
    in_review = sum(1 for t in tasks if t.status == TaskStatusEnum.IN_REVIEW)
    completed = sum(1 for t in tasks if t.status == TaskStatusEnum.COMPLETED)
    overdue = sum(1 for t in tasks if t.due_date < date.today() and t.status != TaskStatusEnum.COMPLETED)

    completion_pct = round((completed / total_tasks) * 100, 1) if total_tasks > 0 else 0.0

    by_priority = {
        p.value: sum(1 for t in tasks if t.priority == p)
        for p in PriorityEnum
    }

    return {
        "role": current_user.role.value,
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "pending_tasks": pending,
        "in_progress_tasks": in_progress,
        "in_review_tasks": in_review,
        "completed_tasks": completed,
        "overdue_tasks": overdue,
        "completion_percentage": completion_pct,
        "status_breakdown": [
            {"name": "Pending", "count": pending},
            {"name": "In Progress", "count": in_progress},
            {"name": "In Review", "count": in_review},
            {"name": "Completed", "count": completed},
        ],
        "priority_breakdown": [
            {"name": k, "count": v} for k, v in by_priority.items()
        ],
    }
