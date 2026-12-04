from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import Project, User, RoleEnum, ProjectStatusEnum
from app.schemas import ProjectCreate, ProjectUpdate, ProjectOut
from app.auth import get_current_user, require_roles

router = APIRouter(prefix="/projects", tags=["Projects"])


def _can_access_project(user: User, project: Project) -> bool:
    if user.role == RoleEnum.ADMIN:
        return True
    if user.role == RoleEnum.PROJECT_MANAGER and project.manager_id == user.id:
        return True
    if user.role == RoleEnum.DEVELOPER and any(d.id == user.id for d in project.developers):
        return True
    return False


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(require_roles([RoleEnum.ADMIN])),
    db: Session = Depends(get_db),
):
    devs = db.query(User).filter(User.id.in_(payload.developer_ids)).all() if payload.developer_ids else []
    project = Project(
        name=payload.name,
        description=payload.description,
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        manager_id=payload.manager_id,
        developers=devs,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=List[ProjectOut])
def list_projects(
    search: Optional[str] = None,
    status_filter: Optional[ProjectStatusEnum] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Project).options(joinedload(Project.manager), joinedload(Project.developers))
    if current_user.role == RoleEnum.PROJECT_MANAGER:
        query = query.filter(Project.manager_id == current_user.id)
    elif current_user.role == RoleEnum.DEVELOPER:
        query = query.filter(Project.developers.any(User.id == current_user.id))

    if search:
        query = query.filter(Project.name.ilike(f"%{search}%"))
    if status_filter:
        query = query.filter(Project.status == status_filter)

    return query.offset(skip).limit(limit).all()


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = (
        db.query(Project)
        .options(joinedload(Project.manager), joinedload(Project.developers))
        .filter(Project.id == project_id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not _can_access_project(current_user, project):
        raise HTTPException(status_code=403, detail="Unauthorized to view this project")
    return project


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(require_roles([RoleEnum.ADMIN])),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "developer_ids" in update_data:
        dev_ids = update_data.pop("developer_ids")
        project.developers = db.query(User).filter(User.id.in_(dev_ids)).all()

    for key, value in update_data.items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    current_user: User = Depends(require_roles([RoleEnum.ADMIN])),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
