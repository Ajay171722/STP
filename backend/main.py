import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import get_settings
from database import init_db
from routes import tasks, reminders, analytics, google_routes

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    from services.reminder_service import process_reminders
    from database import AsyncSessionLocal

    async def run_reminders():
        async with AsyncSessionLocal() as db:
            await process_reminders(db)

    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_reminders,
        IntervalTrigger(minutes=settings.reminder_check_minutes),
        id="reminders",
    )
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(
    title="Smart Task Planner API",
    description="AI-based task prioritization, splitting, and analytics",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(tasks.router)
app.include_router(reminders.router)
app.include_router(analytics.router)
app.include_router(google_routes.router)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Log and return 500 details so we can fix Internal Server Error."""
    tb = traceback.format_exc()
    print("Internal Server Error:", tb)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc), "traceback": tb},
    )


@app.get("/")
def root():
    return {"message": "Smart Task Planner API", "docs": "/docs"}
