"""
Google Sign-In: session cookie + optional Calendar/Classroom. Additive only.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from database import get_db
from auth import get_current_user, get_current_user_or_default, set_session_cookie, clear_session_cookie
from services import google_service

router = APIRouter(prefix="/api/google", tags=["google"])


class CallbackBody(BaseModel):
    code: str


@router.get("/auth-url")
async def get_google_auth_url():
    if not google_service._is_google_configured():
        return {"enabled": False, "auth_url": None}
    url = google_service.get_auth_url(signin_only=True)
    return {"enabled": True, "auth_url": url}


@router.get("/status")
async def google_status(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    acc = await google_service.get_google_account(db, user.id) if user else None
    return {
        "enabled": google_service._is_google_configured(),
        "signed_in": user is not None and user.email != "default@local.dev",
        "user": {"email": user.email, "name": user.name} if user else None,
    }


@router.post("/callback")
async def google_callback(body: CallbackBody, db: AsyncSession = Depends(get_db)):
    if not google_service._is_google_configured():
        raise HTTPException(status_code=503, detail="Google sign-in not configured")
    user = await google_service.sign_in_with_code(db, body.code)
    if not user:
        raise HTTPException(status_code=400, detail="Sign-in failed")
    response = JSONResponse(content={"user": {"email": user.email, "name": user.name}})
    set_session_cookie(response, user.id)
    return response


@router.get("/me")
async def get_me(request: Request, db: AsyncSession = Depends(get_db)):
    """Current user from session (or default). For showing 'Signed in as email'."""
    user = await get_current_user_or_default(request, db)
    return {"user": {"email": user.email, "name": user.name}}


@router.post("/signout")
async def signout():
    response = JSONResponse(content={"signed_in": False})
    clear_session_cookie(response)
    return response


@router.get("/calendar/events")
async def get_calendar_events(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    events = await google_service.fetch_calendar_events(db, user.id)
    return {"events": events}


@router.get("/classroom/items")
async def get_classroom_items(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    items = await google_service.fetch_classroom_items(db, user.id)
    return {"items": items}


@router.post("/disconnect")
async def disconnect_google_account(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    await google_service.disconnect_google(db, user.id)
    return {"linked": False}
