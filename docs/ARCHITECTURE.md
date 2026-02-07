# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                          │
│  Task List │ Add/Edit Task │ Dashboard │ Analytics │ Settings    │
└─────────────────────────────┬───────────────────────────────────┘
                               │ REST API / JSON
┌──────────────────────────────▼───────────────────────────────────┐
│                     BACKEND (FastAPI)                             │
│  ┌─────────────┐ ┌──────────────┐ ┌─────────────┐ ┌────────────┐ │
│  │ Task CRUD   │ │ Priority     │ │ AI Split    │ │ Reminder   │ │
│  │ & Filters   │ │ Algorithm    │ │ & Suggest   │ │ Scheduler  │ │
│  └──────┬──────┘ └──────┬───────┘ └──────┬──────┘ └─────┬──────┘ │
│         │                │                │               │        │
│  ┌──────▼────────────────▼────────────────▼───────────────▼──────┐ │
│  │                    Service Layer                               │ │
│  └─────────────────────────────┬──────────────────────────────────┘ │
│                                │                                     │
│  ┌─────────────────────────────▼──────────────────────────────────┐ │
│  │              SQLite (SQLAlchemy ORM)                            │ │
│  │  users │ tasks │ subtasks │ reminders │ analytics_events        │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

## Components

| Component | Tech | Responsibility |
|-----------|------|----------------|
| Frontend | React, CSS | Task UI, forms, dashboard, charts |
| API | FastAPI | REST endpoints, validation, auth |
| Priority Engine | Python | Score = f(deadline, importance, urgency, workload, ETA) |
| AI Module | Python | Task splitting, next-task suggestion (rule-based) |
| Scheduler | APScheduler / background thread | Check deadlines, send reminders |
| Database | SQLite | Persist users, tasks, reminders, events |

## Data Flow

1. **Task creation**: User → API → DB; priority score computed on save.
2. **Task list**: API loads tasks → applies priority algorithm → returns sorted sections.
3. **AI split**: User submits large task → AI module returns subtasks + dates → API creates tasks.
4. **Reminders**: Scheduler runs every N minutes → queries upcoming/overdue → email + in-app.
5. **Analytics**: API aggregates completed/overdue/category → frontend charts.
