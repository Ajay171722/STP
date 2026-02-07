"""
Deadline-based urgency priority scoring.
Assigns priority_score and section (do_now, do_soon, can_wait).
"""
from __future__ import annotations
from datetime import datetime, timedelta

# Weights: urgency (deadline), importance (user priority), time factor (short task bonus)
W_URGENCY = 0.6
W_IMPORTANCE = 0.3
W_TIME = 0.1
MAX_ESTIMATED_MINUTES = 480  # 8 hours for normalization


def _now_for(deadline: datetime) -> datetime:
    """Return 'now' in same tz as deadline to avoid naive/aware comparison errors."""
    if deadline and getattr(deadline, "tzinfo", None):
        from datetime import timezone
        return datetime.now(timezone.utc)
    return datetime.utcnow()


def _urgency_from_deadline(deadline: datetime) -> float:
    if not deadline:
        return 0.0
    now = _now_for(deadline)
    delta = deadline - now
    days = delta.total_seconds() / 86400
    if days < 0:
        return 100.0  # overdue
    if days <= 0.5:  # today
        return 80.0
    if days <= 1:
        return 60.0
    if days <= 3:
        return 40.0
    if days <= 7:
        return 25.0
    return 10.0


def _importance_value(priority_level: str) -> float:
    m = {"low": 1.0, "medium": 2.0, "high": 3.0}
    return m.get((priority_level or "medium").lower(), 2.0)


def _time_factor(estimated_minutes: int) -> float:
    """Shorter tasks get higher value (0-1)."""
    if estimated_minutes is None or estimated_minutes <= 0:
        return 1.0
    x = min(estimated_minutes, MAX_ESTIMATED_MINUTES)
    return 1.0 - (x / MAX_ESTIMATED_MINUTES)


def compute_priority_score(
    deadline: datetime,
    priority_level: str = "medium",
    estimated_minutes: int = 60,
) -> tuple[float, str]:
    """
    Returns (priority_score, section).
    section is one of: do_now, do_soon, can_wait.
    """
    u = _urgency_from_deadline(deadline)
    imp = _importance_value(priority_level)
    # Scale importance to ~0-30 (so total score is in rough 0-100 range)
    imp_scaled = imp * 10.0
    tf = _time_factor(estimated_minutes or 60)
    tf_scaled = tf * 10.0
    score = W_URGENCY * u + W_IMPORTANCE * imp_scaled + W_TIME * tf_scaled
    # Clamp and section
    score = max(0.0, min(100.0, score))
    now = _now_for(deadline) if deadline else datetime.utcnow()
    if score >= 70 or (deadline and now > deadline):
        section = "do_now"
    elif score >= 40:
        section = "do_soon"
    else:
        section = "can_wait"
    return round(score, 2), section
