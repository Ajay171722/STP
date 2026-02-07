"""
Rule-based AI: suggest the best next task by urgency, shortest duration, and workload balance.
"""
from datetime import datetime
from typing import Optional


def suggest_next_task(tasks: list[dict]) -> Optional[dict]:
    """
    tasks: list of dicts with keys: id, priority_score, deadline, estimated_minutes, status, section.
    Returns the best task to do next, or None if no pending tasks.
    """
    pending = [t for t in tasks if t.get("status") == "pending" and t.get("section")]
    if not pending:
        return None
    # Prefer do_now, then do_soon, then can_wait
    section_order = {"do_now": 0, "do_soon": 1, "can_wait": 2}
    def key(t):
        s = section_order.get(t.get("section", "can_wait"), 3)
        score = -(t.get("priority_score") or 0)
        # Tie-break: shorter estimated time first (quick wins)
        mins = t.get("estimated_minutes") or 9999
        return (s, score, mins)
    pending.sort(key=key)
    return pending[0] if pending else None
