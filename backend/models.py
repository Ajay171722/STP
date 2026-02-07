from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    name = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    tasks = relationship("Task", back_populates="user")
    analytics_events = relationship("AnalyticsEvent", back_populates="user")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    deadline = Column(DateTime, nullable=False)
    priority_level = Column(String(20), default="medium")  # low, medium, high
    category = Column(String(100), default="General")
    estimated_minutes = Column(Integer, default=60)
    priority_score = Column(Float, default=0.0)
    section = Column(String(20), default="can_wait")  # do_now, do_soon, can_wait
    status = Column(String(20), default="pending")  # pending, in_progress, completed
    parent_task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    user = relationship("User", back_populates="tasks")
    reminders = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")
    subtasks_rel = relationship("Subtask", back_populates="task", cascade="all, delete-orphan")

    @property
    def is_overdue(self):
        return self.deadline and self.status != "completed" and datetime.utcnow() > self.deadline


class Subtask(Base):
    __tablename__ = "subtasks"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String(500), nullable=False)
    due_date = Column(DateTime)
    order_idx = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    task = relationship("Task", back_populates="subtasks_rel")


class Reminder(Base):
    __tablename__ = "reminders"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    remind_at = Column(DateTime, nullable=False)
    sent = Column(Boolean, default=False)
    channel = Column(String(20), default="email")  # email, desktop
    task = relationship("Task", back_populates="reminders")


class GoogleAccount(Base):
    """Optional: one per user for Calendar + Classroom."""
    __tablename__ = "google_accounts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    refresh_token = Column(Text, nullable=False)
    access_token = Column(Text, nullable=False)
    token_expiry = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_type = Column(String(50), nullable=False)  # completed, overdue, created
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    category = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="analytics_events")
