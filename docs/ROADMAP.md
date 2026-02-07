# Smart AI-Based Task Planner — Project Roadmap

## Phase 1: Foundation (Week 1)
- [x] Project setup: FastAPI backend, React frontend, SQLite
- [x] Database schema design and migrations
- [x] User model and simple auth (session/local)
- [x] Task CRUD API and basic UI

## Phase 2: Priority Engine (Week 1–2)
- [x] Deadline-based urgency algorithm
- [x] Priority score computation (deadline, importance, workload, ETA)
- [x] Sections: "Do Now", "Do Soon", "Can Wait"
- [x] Sort and filter by priority/date

## Phase 3: AI Features (Week 2)
- [x] Rule-based AI task splitting (large task → subtasks + schedule)
- [x] AI suggestion: best next task (urgency, duration, workload balance)
- [ ] Optional: NLP for task parsing (future)

## Phase 4: Reminders & Notifications (Week 2–3)
- [x] Background job for reminder checks
- [x] Email reminders (SMTP)
- [x] Desktop notifications (Web Push / in-app)
- [x] Overdue and high-priority alerts

## Phase 5: Analytics (Week 3)
- [x] Tasks completed per week
- [x] Overdue trends
- [x] Category-wise distribution
- [x] Performance insights and charts

## Phase 6: Hackathon Polish (Week 3–4)
- [ ] Docker / single-command run
- [ ] Environment config and README
- [ ] Optional: ML-based priority (future)
