import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from config import get_settings
from models import Task, Reminder, User


async def create_reminder(db: AsyncSession, task_id: int, remind_at: datetime, channel: str = "email") -> Reminder:
    r = Reminder(task_id=task_id, remind_at=remind_at, channel=channel)
    db.add(r)
    await db.flush()
    return r


async def get_pending_reminders(db: AsyncSession, due_before: datetime):
    q = select(Reminder).where(and_(Reminder.sent == False, Reminder.remind_at <= due_before))
    r = await db.execute(q)
    return list(r.scalars().all())


async def mark_reminder_sent(db: AsyncSession, reminder_id: int):
    r = await db.execute(select(Reminder).where(Reminder.id == reminder_id))
    rem = r.scalar_one_or_none()
    if rem:
        rem.sent = True


def send_email(to_email: str, subject: str, body: str) -> bool:
    s = get_settings()
    if not s.smtp_host or not s.from_email:
        return False
    try:
        msg = MIMEMultipart()
        msg["From"] = s.from_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        with smtplib.SMTP(s.smtp_host, s.smtp_port) as server:
            if s.smtp_user and s.smtp_password:
                server.starttls()
                server.login(s.smtp_user, s.smtp_password)
            server.send_message(msg)
        return True
    except Exception:
        return False


async def process_reminders(db: AsyncSession):
    from database import AsyncSessionLocal
    due_before = datetime.utcnow()
    reminders = await get_pending_reminders(db, due_before)
    for rem in reminders:
        r = await db.execute(select(Task, User).join(User, Task.user_id == User.id).where(Task.id == rem.task_id))
        row = r.one_or_none()
        if not row:
            await mark_reminder_sent(db, rem.id)
            continue
        task, user = row
        if task.status == "completed":
            await mark_reminder_sent(db, rem.id)
            continue
        email = getattr(user, "email", None)
        if rem.channel == "email" and email and email != "default@local.dev":
            ok = send_email(
                email,
                f"Reminder: {task.title}",
                f"Task '{task.title}' is due on {task.deadline}. Don't forget to complete it!",
            )
        await mark_reminder_sent(db, rem.id)
    await db.commit()
