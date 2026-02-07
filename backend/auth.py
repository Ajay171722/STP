"""
Simple session: signed cookie with user_id. No change to task/priority logic.
"""
import hmac
import hashlib
from fastapi import Request, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from database import get_db
from models import User

COOKIE_NAME = "session"
MAX_AGE = 30 * 24 * 3600  # 30 days


def _sign(user_id: int) -> str:
    s = get_settings()
    raw = f"{user_id}"
    sig = hmac.new(s.secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"


def _verify(value: str) -> int | None:
    if not value or "." not in value:
        return None
    raw, sig = value.rsplit(".", 1)
    try:
        user_id = int(raw)
    except ValueError:
        return None
    if hmac.compare_digest(_sign(user_id), value):
        return user_id
    return None


def set_session_cookie(response, user_id: int) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=_sign(user_id),
        max_age=MAX_AGE,
        path="/",
        httponly=True,
        samesite="lax",
    )


def clear_session_cookie(response) -> None:
    response.delete_cookie(key=COOKIE_NAME, path="/")


async def get_current_user(request: Request, db: AsyncSession) -> User | None:
    """Returns User if valid session cookie, else None."""
    cookie = request.cookies.get(COOKIE_NAME)
    user_id = _verify(cookie) if cookie else None
    if user_id is None:
        return None
    r = await db.execute(select(User).where(User.id == user_id))
    return r.scalar_one_or_none()


async def get_current_user_or_default(request: Request, db: AsyncSession):
    """Use for routes: signed-in user if cookie present, else default user (backward compat)."""
    from services.task_service import get_or_create_default_user
    user = await get_current_user(request, db)
    if user is not None:
        return user
    return await get_or_create_default_user(db)
