"""
Rule-based AI: split a large task into subtasks and schedule across days.
Input: title, description, total_days, optional category/priority.
Output: list of {title, due_date, order_idx}.
"""
from __future__ import annotations
import re
from datetime import datetime, timedelta, timezone
from typing import Optional


def _naive_utc(dt: datetime | None) -> datetime | None:
    """Convert to naive UTC for SQLite/safe comparison."""
    if dt is None:
        return None
    if getattr(dt, "tzinfo", None) is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


# Common phase names for generic projects
DEFAULT_PHASES = [
    "Research and planning",
    "Core implementation",
    "Testing and refinement",
    "Final review and submission",
]


def _parse_days_from_text(text: str) -> Optional[int]:
    """Try to extract 'N days' or 'in N days' from text."""
    if not text:
        return None
    text = (text or "").lower()
    # e.g. "5 days", "in 3 days", "within 2 days"
    m = re.search(r"(?:in|within|for)?\s*(\d+)\s*day", text)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*day", text)
    if m:
        return int(m.group(1))
    return None


def _split_into_phases(title: str, description: str, num_subtasks: int) -> list[str]:
    """Generate subtask titles. Uses DEFAULT_PHASES or generic 'Part 1', 'Part 2'."""
    combined = f"{title} {description or ''}".lower()
    if num_subtasks <= len(DEFAULT_PHASES):
        return DEFAULT_PHASES[:num_subtasks]
    return [f"Part {i+1}: {title}" for i in range(num_subtasks)]


def split_task(
    title: str,
    description: Optional[str] = None,
    total_days: Optional[int] = None,
    deadline: Optional[datetime] = None,
    max_subtasks: int = 7,
) -> list[dict]:
    """
    Returns list of {"title": str, "due_date": datetime.date, "order_idx": int}.
    If total_days not provided, tries to parse from title+description or uses 5.
    If deadline provided, subtasks are spread from today to deadline.
    """
    if total_days is None:
        total_days = _parse_days_from_text(f"{title} {description or ''}") or 5
    total_days = max(1, min(total_days, max_subtasks))
    start = datetime.utcnow()
    if deadline and isinstance(deadline, datetime):
        end = _naive_utc(deadline)
        if end is None or end < start:
            end = start + timedelta(days=total_days)
        delta_days = max(1, (end - start).days)
        total_days = min(total_days, delta_days)
    else:
        end = start + timedelta(days=total_days)

    step = (end - start).total_seconds() / total_days
    phases = _split_into_phases(title, description or "", total_days)
    result = []
    for i, phase_title in enumerate(phases):
        due = start + timedelta(seconds=step * (i + 0.5))
        result.append({
            "title": phase_title,
            "due_date": due.date() if hasattr(due, "date") else due,
            "order_idx": i,
        })
    return result
