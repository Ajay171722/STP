# Analytics Dashboard Design

## Metrics

1. **Tasks completed this week** — Count of tasks with `status=completed` and `completed_at` in current week.
2. **Overdue** — Count of tasks with `deadline < now` and `status != completed`.
3. **Total pending** — Count of tasks with `status=pending`.

## Charts

- **Tasks completed per week**: Bar chart, last 8 weeks. X: week start date, Y: count.
- **Category distribution**: Pie chart of pending + in_progress tasks by category.

## Insights (rule-based)

- If overdue > 0: show warning to complete or reschedule.
- If completed_this_week > 0: positive reinforcement.
- If all on track: suggest using "Suggested next task".
- Empty state: prompt to add and complete tasks.

## Implementation

- Backend: `GET /api/analytics` returns `AnalyticsSummary` (see `schemas.py`).
- Frontend: `Analytics.jsx` uses Recharts for Bar and Pie; stats cards and insight list.
