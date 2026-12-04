from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import Task, Project, User, Comment, ActivityLog, RoleEnum, PriorityEnum, TaskStatusEnum
from app.schemas import TaskCreate, TaskUpdate, TaskOut, CommentCreate, CommentOut, ActivityOut
from app.auth import get_current_user, require_roles

router = APIRouter(prefix="/tasks", tags=["Tasks, Comments & Activity"])


def _serialize_task(task: Task) -> TaskOut:
    is_overdue = bool(task.due_date < date.today() and task.status != TaskStatusEnum.COMPLETED)
    out = TaskOut.model_validate(task)
    out.is_overdue = is_overdue
    return out


def _can_access_task(user: User, task: Task) -> bool:
    if user.role == RoleEnum.ADMIN:
        return True
    if user.role == RoleEnum.PROJECT_MANAGER and task.project and task.project.manager_id == user.id:
        return True
    if user.role == RoleEnum.DEVELOPER and task.assigned_to == user.id:
        return True
    return False


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: User = Depends(require_roles([RoleEnum.ADMIN, RoleEnum.PROJECT_MANAGER])),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if current_user.role == RoleEnum.PROJECT_MANAGER and project.manager_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only create tasks in your assigned projects")

    task = Task(**payload.model_dump())
    db.add(task)
    db.flush()
    db.add(ActivityLog(task_id=task.id, actor_id=current_user.id, action=f"Task created with status '{task.status.value}'"))
    db.commit()
    db.refresh(task)
    return _serialize_task(task)


@router.get("", response_model=List[TaskOut])
def list_tasks(
    search: Optional[str] = None,
    status_filter: Optional[TaskStatusEnum] = Query(None, alias="status"),
    priority: Optional[PriorityEnum] = None,
    sort_by: str = Query("due_date", pattern="^(due_date|created_at)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Task).options(joinedload(Task.assignee), joinedload(Task.project))

    if current_user.role == RoleEnum.PROJECT_MANAGER:
        query = query.join(Project).filter(Project.manager_id == current_user.id)
    elif current_user.role == RoleEnum.DEVELOPER:
        query = query.filter(Task.assigned_to == current_user.id)

    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority:
        query = query.filter(Task.priority == priority)

    order_col = Task.due_date.asc() if sort_by == "due_date" else Task.created_at.desc()
    tasks = query.order_by(order_col).offset(skip).limit(limit).all()
    return [_serialize_task(t) for t in tasks]


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.assignee), joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_access_task(current_user, task):
        raise HTTPException(status_code=403, detail="Unauthorized to access this task")
    return _serialize_task(task)


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_access_task(current_user, task):
        raise HTTPException(status_code=403, detail="Unauthorized to modify this task")

    update_data = payload.model_dump(exclude_unset=True)

    # Developers can only update task status
    if current_user.role == RoleEnum.DEVELOPER:
        disallowed = set(update_data.keys()) - {"status"}
        if disallowed:
            raise HTTPException(status_code=403, detail="Developers can only update task status")

    if "status" in update_data and update_data["status"] != task.status:
        old_s = task.status.value
        new_s = update_data["status"].value
        db.add(ActivityLog(task_id=task.id, actor_id=current_user.id, action=f"Status changed from '{old_s}' to '{new_s}'"))

    if "assigned_to" in update_data and update_data["assigned_to"] != task.assigned_to:
        db.add(ActivityLog(task_id=task.id, actor_id=current_user.id, action=f"Reassigned task to user ID {update_data['assigned_to']}"))

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return _serialize_task(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(require_roles([RoleEnum.ADMIN, RoleEnum.PROJECT_MANAGER])),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if current_user.role == RoleEnum.PROJECT_MANAGER and task.project.manager_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized to delete this task")
    db.delete(task)
    db.commit()


@router.post("/{task_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    task_id: int,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_access_task(current_user, task):
        raise HTTPException(status_code=403, detail="Unauthorized to comment on this task")

    comment = Comment(task_id=task.id, user_id=current_user.id, content=payload.content)
    db.add(comment)
    db.add(ActivityLog(task_id=task.id, actor_id=current_user.id, action="Added a comment"))
    db.commit()
    db.refresh(comment)
    return comment


@router.get("/{task_id}/comments", response_model=List[CommentOut])
def list_comments(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_access_task(current_user, task):
        raise HTTPException(status_code=403, detail="Unauthorized")
    return db.query(Comment).options(joinedload(Comment.author)).filter(Comment.task_id == task_id).order_by(Comment.created_at.asc()).all()


@router.get("/{task_id}/activities", response_model=List[ActivityOut])
def list_activities(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).options(joinedload(Task.project)).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_access_task(current_user, task):
        raise HTTPException(status_code=403, detail="Unauthorized")
    return db.query(ActivityLog).options(joinedload(ActivityLog.actor)).filter(ActivityLog.task_id == task_id).order_by(ActivityLog.created_at.desc()).all()
