from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models import RoleEnum, ProjectStatusEnum, PriorityEnum, TaskStatusEnum


class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: RoleEnum = RoleEnum.DEVELOPER


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRoleUpdate(BaseModel):
    role: RoleEnum


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: RoleEnum
    created_at: datetime

    class Config:
        from_attributes = True


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    description: Optional[str] = None
    status: ProjectStatusEnum = ProjectStatusEnum.ACTIVE
    start_date: date
    end_date: date
    manager_id: Optional[int] = None
    developer_ids: List[int] = []

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, v, info):
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("end_date cannot be earlier than start_date")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=160)
    description: Optional[str] = None
    status: Optional[ProjectStatusEnum] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    manager_id: Optional[int] = None
    developer_ids: Optional[List[int]] = None


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: ProjectStatusEnum
    start_date: date
    end_date: date
    manager: Optional[UserOut]
    developers: List[UserOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None
    project_id: int
    assigned_to: Optional[int] = None
    priority: PriorityEnum = PriorityEnum.MEDIUM
    status: TaskStatusEnum = TaskStatusEnum.PENDING
    start_date: date
    due_date: date

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v, info):
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("due_date cannot be earlier than start_date")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = None
    assigned_to: Optional[int] = None
    priority: Optional[PriorityEnum] = None
    status: Optional[TaskStatusEnum] = None
    start_date: Optional[date] = None
    due_date: Optional[date] = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    project_id: int
    assigned_to: Optional[int]
    assignee: Optional[UserOut]
    priority: PriorityEnum
    status: TaskStatusEnum
    start_date: date
    due_date: date
    is_overdue: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class CommentOut(BaseModel):
    id: int
    task_id: int
    content: str
    created_at: datetime
    author: Optional[UserOut]

    class Config:
        from_attributes = True


class ActivityOut(BaseModel):
    id: int
    task_id: int
    action: str
    created_at: datetime
    actor: Optional[UserOut]

    class Config:
        from_attributes = True
