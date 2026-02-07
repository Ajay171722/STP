from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field


class UserBase(BaseModel):
    email: str
    name: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: datetime
    priority_level: str = "medium"
    category: str = "General"
    estimated_minutes: int = 60


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    priority_level: Optional[str] = None
    category: Optional[str] = None
    estimated_minutes: Optional[int] = None
    status: Optional[str] = None


class TaskResponse(TaskBase):
    id: int
    user_id: int
    priority_score: float
    section: str
    status: str
    parent_task_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    is_overdue: bool = False
    class Config:
        from_attributes = True


class SubtaskCreate(BaseModel):
    title: str
    due_date: Optional[date] = None
    order_idx: int = 0


class SubtaskResponse(BaseModel):
    id: int
    task_id: int
    title: str
    due_date: Optional[datetime] = None
    order_idx: int
    completed: bool
    class Config:
        from_attributes = True


class TaskSplitRequest(BaseModel):
    title: str
    description: Optional[str] = None
    total_days: Optional[int] = None
    deadline: Optional[datetime] = None
    category: str = "General"
    priority_level: str = "medium"


class TaskSplitItem(BaseModel):
    title: str
    due_date: date
    order_idx: int


class TaskSplitResponse(BaseModel):
    subtasks: List[TaskSplitItem]
    message: str = "Task split into subtasks. Add as separate tasks or subtasks."


class SuggestionResponse(BaseModel):
    task: Optional[TaskResponse] = None
    message: str


class ReminderCreate(BaseModel):
    task_id: int
    remind_at: datetime
    channel: str = "email"


class ReminderResponse(BaseModel):
    id: int
    task_id: int
    remind_at: datetime
    sent: bool
    channel: str
    class Config:
        from_attributes = True


class AnalyticsSummary(BaseModel):
    tasks_completed_this_week: int
    tasks_overdue: int
    total_pending: int
    category_distribution: dict
    completed_per_week: List[dict]  # [{week: str, count: int}, ...]
    overdue_trend: List[dict]
