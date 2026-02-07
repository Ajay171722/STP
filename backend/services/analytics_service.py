from datetime import datetime, timedelta
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from models import Task, AnalyticsEvent


async def get_analytics_summary(db: AsyncSession, user_id: int) -> dict:
    now = datetime.utcnow()
    week_start = now - timedelta(days=now.weekday())
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    # Tasks completed this week
    r = await db.execute(
        select(func.count(Task.id)).where(
            and_(Task.user_id == user_id, Task.status == "completed", Task.completed_at >= week_start)
        )
    )
    tasks_completed_this_week = r.scalar() or 0

    # Overdue count
    r = await db.execute(
        select(func.count(Task.id)).where(
            and_(Task.user_id == user_id, Task.status != "completed", Task.deadline < now)
        )
    )
    tasks_overdue = r.scalar() or 0

    # Total pending
    r = await db.execute(select(func.count(Task.id)).where(and_(Task.user_id == user_id, Task.status == "pending")))
    total_pending = r.scalar() or 0

    # Category distribution (pending + in_progress)
    r = await db.execute(
        select(Task.category, func.count(Task.id))
        .where(and_(Task.user_id == user_id, Task.status.in_(["pending", "in_progress"])))
        .group_by(Task.category)
    )
    category_distribution = {row[0]: row[1] for row in r.all()}

    # Completed per week (last 8 weeks)
    completed_per_week = []
    for i in range(8):
        ws = week_start - timedelta(weeks=i)
        we = ws + timedelta(weeks=1)
        r = await db.execute(
            select(func.count(Task.id)).where(
                and_(Task.user_id == user_id, Task.status == "completed", Task.completed_at >= ws, Task.completed_at < we)
            )
        )
        count = r.scalar() or 0
        completed_per_week.append({"week": ws.strftime("%Y-%m-%d"), "count": count})
    completed_per_week.reverse()

    # Overdue trend (last 7 days: count of tasks that became overdue each day - simplified as current overdue)
    overdue_trend = [{"date": (now - timedelta(days=i)).strftime("%Y-%m-%d"), "count": tasks_overdue} for i in range(7)]

    return {
        "tasks_completed_this_week": tasks_completed_this_week,
        "tasks_overdue": tasks_overdue,
        "total_pending": total_pending,
        "category_distribution": category_distribution,
        "completed_per_week": completed_per_week,
        "overdue_trend": overdue_trend,
    }
