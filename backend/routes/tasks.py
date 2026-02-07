from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from auth import get_current_user_or_default
from schemas import TaskCreate, TaskUpdate, TaskResponse, TaskSplitRequest, TaskSplitResponse, TaskSplitItem, SuggestionResponse
from services.task_service import (
    create_task,
    update_task,
    delete_task,
    get_task,
    list_tasks,
    get_split_suggestions,
    get_next_suggestion,
)
from datetime import datetime

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def _is_overdue(deadline, status):
    if not deadline or status == "completed":
        return False
    try:
        from priority_algorithm import _now_for
        return _now_for(deadline) > deadline
    except Exception:
        return False


def task_to_response(t):
    return TaskResponse(
        id=t.id,
        user_id=t.user_id,
        title=t.title,
        description=t.description,
        deadline=t.deadline,
        priority_level=t.priority_level,
        category=t.category,
        estimated_minutes=t.estimated_minutes,
        priority_score=t.priority_score,
        section=t.section,
        status=t.status,
        parent_task_id=t.parent_task_id,
        created_at=t.created_at,
        updated_at=t.updated_at,
        completed_at=t.completed_at,
        is_overdue=_is_overdue(t.deadline, t.status),
    )


@router.get("", response_model=list[TaskResponse])
async def get_tasks(request: Request, status: str | None = None, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    tasks = await list_tasks(db, user.id, status=status)
    return [task_to_response(t) for t in tasks]


@router.get("/sections")
async def get_tasks_by_sections(request: Request, status: str | None = None, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    tasks = await list_tasks(db, user.id, status=status)
    do_now = [task_to_response(t) for t in tasks if t.section == "do_now"]
    do_soon = [task_to_response(t) for t in tasks if t.section == "do_soon"]
    can_wait = [task_to_response(t) for t in tasks if t.section == "can_wait"]
    return {"do_now": do_now, "do_soon": do_soon, "can_wait": can_wait}


@router.post("", response_model=TaskResponse)
async def add_task(request: Request, data: TaskCreate, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    task = await create_task(db, user.id, data)
    return task_to_response(task)


@router.get("/suggest", response_model=SuggestionResponse)
async def suggest_next(request: Request, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    task = await get_next_suggestion(db, user.id)
    if not task:
        return SuggestionResponse(message="No pending tasks. Add a task to get a suggestion!")
    return SuggestionResponse(task=task_to_response(task), message="Suggested next task based on urgency and workload.")


@router.post("/split", response_model=TaskSplitResponse)
async def split_large_task(req: TaskSplitRequest, db: AsyncSession = Depends(get_db)):
    items = await get_split_suggestions(req)
    subtasks = [TaskSplitItem(title=x["title"], due_date=x["due_date"], order_idx=x["order_idx"]) for x in items]
    return TaskSplitResponse(subtasks=subtasks)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_one_task(request: Request, task_id: int, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    task = await get_task(db, task_id, user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_to_response(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def patch_task(request: Request, task_id: int, data: TaskUpdate, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    task = await update_task(db, task_id, user.id, data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.commit()
    return task_to_response(task)


@router.delete("/{task_id}")
async def remove_task(request: Request, task_id: int, db: AsyncSession = Depends(get_db)):
    user = await get_current_user_or_default(request, db)
    ok = await delete_task(db, task_id, user.id)
    if not ok:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.commit()
    return {"message": "Task deleted"}
