from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from auth import get_current_user_or_default
from schemas import AnalyticsSummary
from services.analytics_service import get_analytics_summary

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("", response_model=AnalyticsSummary)
async def analytics(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    data = await get_analytics_summary(db, user.id)
    return AnalyticsSummary(**data)
