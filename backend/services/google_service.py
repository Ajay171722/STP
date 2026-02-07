"""
Google Calendar and Classroom integration.
Uses OAuth2 and REST APIs via httpx. No change to existing task/priority code.
"""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from models import User, GoogleAccount

# Sign-in only: openid email profile (no Calendar/Classroom)
SCOPES_SIGNIN = "openid email profile"
SCOPES = " ".join([
    "https://www.googleapis.com/auth/calendar.events.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/classroom.courses.readonly",
    "https://www.googleapis.com/auth/classroom.coursework.me.readonly",
])
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
CALENDAR_LIST = "https://www.googleapis.com/calendar/v3/calendars/primary/events"
CLASSROOM_COURSES = "https://classroom.googleapis.com/v1/courses"
CLASSROOM_COURSEWORK = "https://classroom.googleapis.com/v1/courses/{course_id}/courseWork"


def _is_google_configured() -> bool:
    s = get_settings()
    return bool(s.google_client_id and s.google_client_secret)


def get_auth_url(state: str = "default", signin_only: bool = True) -> str | None:
    if not _is_google_configured():
        return None
    s = get_settings()
    scope = SCOPES_SIGNIN if signin_only else SCOPES
    params = {
        "client_id": s.google_client_id,
        "redirect_uri": s.google_redirect_uri,
        "response_type": "code",
        "scope": scope,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{AUTH_URL}?{urlencode(params)}"


async def sign_in_with_code(db: AsyncSession, code: str) -> User | None:
    """Exchange code for tokens, fetch userinfo, get_or_create User by email. Returns User or None."""
    if not _is_google_configured():
        return None
    s = get_settings()
    async with httpx.AsyncClient() as client:
        r = await client.post(
            TOKEN_URL,
            data={
                "client_id": s.google_client_id,
                "client_secret": s.google_client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": s.google_redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if r.status_code != 200:
            return None
        data = r.json()
        access = data.get("access_token")
        if not access:
            return None
        r2 = await client.get(USERINFO_URL, headers={"Authorization": f"Bearer {access}"})
        if r2.status_code != 200:
            return None
        info = r2.json()
    email = info.get("email") or (f"{info.get('id', '')}@google.user" if info.get("id") else "unknown@google.user")
    name = info.get("name") or (info.get("email") or "user").split("@")[0]
    rr = await db.execute(select(User).where(User.email == email))
    user = rr.scalar_one_or_none()
    if not user:
        user = User(email=email, name=name)
        db.add(user)
        await db.flush()
    else:
        user.name = name
    # Store tokens for optional Calendar/Classroom later
    refresh = data.get("refresh_token")
    if refresh:
        expires_in = data.get("expires_in", 3600)
        expiry = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None
        existing = await db.execute(select(GoogleAccount).where(GoogleAccount.user_id == user.id))
        acc = existing.scalar_one_or_none()
        if acc:
            acc.access_token = access
            acc.refresh_token = refresh
            acc.token_expiry = expiry
        else:
            acc = GoogleAccount(user_id=user.id, access_token=access, refresh_token=refresh, token_expiry=expiry)
            db.add(acc)
    return user


async def exchange_code_for_tokens(db: AsyncSession, user_id: int, code: str) -> bool:
    if not _is_google_configured():
        return False
    s = get_settings()
    async with httpx.AsyncClient() as client:
        r = await client.post(
            TOKEN_URL,
            data={
                "client_id": s.google_client_id,
                "client_secret": s.google_client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": s.google_redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    if r.status_code != 200:
        return False
    data = r.json()
    access = data.get("access_token")
    refresh = data.get("refresh_token")
    if not access or not refresh:
        return False
    expires_in = data.get("expires_in", 3600)
    expiry = datetime.utcnow() + timedelta(seconds=expires_in) if expires_in else None

    existing = await db.execute(select(GoogleAccount).where(GoogleAccount.user_id == user_id))
    acc = existing.scalar_one_or_none()
    if acc:
        acc.access_token = access
        acc.refresh_token = refresh
        acc.token_expiry = expiry
    else:
        acc = GoogleAccount(user_id=user_id, access_token=access, refresh_token=refresh, token_expiry=expiry)
        db.add(acc)
    return True


async def _ensure_valid_token(db: AsyncSession, acc: GoogleAccount) -> bool:
    """Refresh access token if expired or soon to expire."""
    if acc.token_expiry and (acc.token_expiry - datetime.utcnow()).total_seconds() > 300:
        return True
    s = get_settings()
    async with httpx.AsyncClient() as client:
        r = await client.post(
            TOKEN_URL,
            data={
                "client_id": s.google_client_id,
                "client_secret": s.google_client_secret,
                "refresh_token": acc.refresh_token,
                "grant_type": "refresh_token",
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    if r.status_code != 200:
        return False
    data = r.json()
    acc.access_token = data.get("access_token", acc.access_token)
    acc.token_expiry = datetime.utcnow() + timedelta(seconds=data.get("expires_in", 3600))
    return True


async def get_google_account(db: AsyncSession, user_id: int) -> GoogleAccount | None:
    r = await db.execute(select(GoogleAccount).where(GoogleAccount.user_id == user_id))
    return r.scalar_one_or_none()


async def fetch_calendar_events(db: AsyncSession, user_id: int, max_results: int = 20) -> list[dict]:
    acc = await get_google_account(db, user_id)
    if not acc or not await _ensure_valid_token(db, acc):
        return []
    time_min = datetime.utcnow()
    time_max = time_min + timedelta(days=14)
    params = {
        "timeMin": time_min.isoformat() + "Z",
        "timeMax": time_max.isoformat() + "Z",
        "singleEvents": "true",
        "orderBy": "startTime",
        "maxResults": max_results,
    }
    async with httpx.AsyncClient() as client:
        r = await client.get(
            CALENDAR_LIST,
            params=params,
            headers={"Authorization": f"Bearer {acc.access_token}"},
        )
    if r.status_code != 200:
        return []
    data = r.json()
    out = []
    for item in data.get("items", []):
        start = item.get("start", {})
        dt = start.get("dateTime") or start.get("date")
        if not dt:
            continue
        out.append({
            "id": item.get("id"),
            "summary": item.get("summary", "(No title)"),
            "description": item.get("description") or "",
            "start": dt,
            "end": (item.get("end", {}) or {}).get("dateTime") or (item.get("end", {}) or {}).get("date"),
            "source": "calendar",
        })
    return out


async def fetch_classroom_items(db: AsyncSession, user_id: int) -> list[dict]:
    acc = await get_google_account(db, user_id)
    if not acc or not await _ensure_valid_token(db, acc):
        return []
    auth = f"Bearer {acc.access_token}"
    async with httpx.AsyncClient() as client:
        r = await client.get(CLASSROOM_COURSES, params={"courseStates": "ACTIVE"}, headers={"Authorization": auth})
    if r.status_code != 200:
        return []
    courses = {c["id"]: c.get("name", "Course") for c in r.json().get("courses", [])}
    out = []
    async with httpx.AsyncClient() as client2:
        for course_id, course_name in courses.items():
            url = CLASSROOM_COURSEWORK.format(course_id=course_id)
            r2 = await client2.get(url, headers={"Authorization": auth})
            if r2.status_code != 200:
                continue
            for cw in r2.json().get("courseWork", []):
                due_date = cw.get("dueDate") or {}
                year = due_date.get("year")
                month = due_date.get("month")
                day = due_date.get("day")
                due_str = f"{year}-{month:02d}-{day:02d}" if year and month and day else None
                out.append({
                    "id": cw.get("id"),
                    "title": cw.get("title", "(No title)"),
                    "description": cw.get("description", "") or "",
                    "courseId": course_id,
                    "courseName": course_name,
                    "dueDate": due_str,
                    "source": "classroom",
                })
    out.sort(key=lambda x: (x.get("dueDate") or ""))
    return out


async def disconnect_google(db: AsyncSession, user_id: int) -> bool:
    r = await db.execute(select(GoogleAccount).where(GoogleAccount.user_id == user_id))
    acc = r.scalar_one_or_none()
    if not acc:
        return True
    await db.delete(acc)
    return True
