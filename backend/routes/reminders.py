from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from auth import get_current_user_or_default
from schemas import ReminderCreate, ReminderResponse
from services.reminder_service import create_reminder
from sqlalchemy import select
from models import Task

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.post("", response_model=ReminderResponse)
async def add_reminder(request: Request, data: ReminderCreate, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    r = await db.execute(select(Task).where(Task.id == data.task_id, Task.user_id == user.id))
    task = r.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    rem = await create_reminder(db, data.task_id, data.remind_at, data.channel)
    await db.commit()
    return ReminderResponse(id=rem.id, task_id=rem.task_id, remind_at=rem.remind_at, sent=rem.sent, channel=rem.channel)
