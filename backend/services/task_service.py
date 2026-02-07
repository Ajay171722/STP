from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from models import Task, User, AnalyticsEvent, Subtask
from priority_algorithm import compute_priority_score
from ai_task_splitting import split_task
from ai_suggestions import suggest_next_task
from schemas import TaskCreate, TaskUpdate, TaskSplitRequest


def _naive_utc(dt):
    """Convert datetime to naive UTC for SQLite. Leave naive datetimes as-is (assume UTC)."""
    if dt is None:
        return None
    if getattr(dt, "tzinfo", None) is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


async def get_or_create_default_user(db: AsyncSession) -> User:
    r = await db.execute(select(User).limit(1))
    user = r.scalar_one_or_none()
    if user:
        return user
    user = User(email="default@local.dev", name="Default User")
    db.add(user)
    await db.flush()
    return user


async def recompute_and_assign(task: Task) -> None:
    score, section = compute_priority_score(
        task.deadline,
        task.priority_level,
        task.estimated_minutes,
    )
    task.priority_score = score
    task.section = section


async def create_task(db: AsyncSession, user_id: int, data: TaskCreate) -> Task:
    payload = data.model_dump()
    # Normalize deadline to naive UTC for SQLite
    if "deadline" in payload and payload["deadline"]:
        payload["deadline"] = _naive_utc(payload["deadline"])
    task = Task(user_id=user_id, **payload)
    db.add(task)
    await db.flush()
    await recompute_and_assign(task)
    await db.flush()
    evt = AnalyticsEvent(user_id=user_id, event_type="created", task_id=task.id, category=task.category or "General")
    db.add(evt)
    return task


async def update_task(db: AsyncSession, task_id: int, user_id: int, data: TaskUpdate) -> Task | None:
    r = await db.execute(select(Task).where(and_(Task.id == task_id, Task.user_id == user_id)))
    task = r.scalar_one_or_none()
    if not task:
        return None
    for k, v in data.model_dump(exclude_unset=True).items():
        if k == "deadline" and v is not None:
            v = _naive_utc(v)
        setattr(task, k, v)
    if getattr(data, "status", None) == "completed":
        task.completed_at = datetime.utcnow()
        evt = AnalyticsEvent(user_id=user_id, event_type="completed", task_id=task.id, category=task.category)
        db.add(evt)
    await recompute_and_assign(task)
    return task


async def delete_task(db: AsyncSession, task_id: int, user_id: int) -> bool:
    r = await db.execute(select(Task).where(and_(Task.id == task_id, Task.user_id == user_id)))
    task = r.scalar_one_or_none()
    if not task:
        return False
    await db.delete(task)
    return True


async def get_task(db: AsyncSession, task_id: int, user_id: int) -> Task | None:
    r = await db.execute(select(Task).where(and_(Task.id == task_id, Task.user_id == user_id)))
    return r.scalar_one_or_none()


async def list_tasks(db: AsyncSession, user_id: int, status: str | None = None) -> list[Task]:
    q = select(Task).where(Task.user_id == user_id).order_by(Task.priority_score.desc(), Task.deadline.asc())
    if status:
        q = q.where(Task.status == status)
    r = await db.execute(q)
    tasks = list(r.scalars().all())
    for t in tasks:
        await recompute_and_assign(t)
    tasks.sort(key=lambda t: (-t.priority_score, t.deadline or datetime.max))
    return tasks


async def get_split_suggestions(req: TaskSplitRequest) -> list[dict]:
    return split_task(
        req.title,
        req.description,
        req.total_days,
        req.deadline,
    )


async def get_next_suggestion(db: AsyncSession, user_id: int) -> Task | None:
    tasks = await list_tasks(db, user_id, status="pending")
    dicts = [
        {
            "id": t.id,
            "priority_score": t.priority_score,
            "deadline": t.deadline,
            "estimated_minutes": t.estimated_minutes,
            "status": t.status,
            "section": t.section,
        }
        for t in tasks
    ]
    suggested = suggest_next_task(dicts)
    if not suggested:
        return None
    return await get_task(db, suggested["id"], user_id)
