# Smart AI-Based Task Planner

A hackathon-ready web app for students and professionals that manages tasks with **dynamic priority scoring**, **AI task splitting**, **smart suggestions**, **reminders**, and **analytics**.

## Features

- **Task management**: Add, edit, delete, view tasks (title, description, deadline, priority, category, estimated time).
- **Dynamic priority**: Algorithm scores tasks by deadline urgency, importance, and duration; sections **Do Now**, **Do Soon**, **Can Wait**.
- **AI task splitting**: Enter a large task (e.g. "Complete mini project in 5 days") and get subtasks scheduled across days.
- **AI suggestion**: Best next task based on urgency, shortest duration, and workload balance.
- **Reminders**: Set email reminders for tasks; backend runs a periodic job to send them.
- **Analytics**: Tasks completed per week, overdue count, category distribution, and simple insights.

## Tech Stack

| Layer    | Tech        |
|----------|-------------|
| Backend  | Python, FastAPI, SQLAlchemy (async), SQLite |
| Frontend | React, Vite, React Router, Recharts |
| DB       | SQLite (file: `smart_planner.db`) |

## Quick Start

### Backend

```bash
cd backend
# Use "py" on Windows if "python" opens the Store; otherwise use "python"
py -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

Requires **Node.js** (includes npm). If `npm` is not recognized, [install Node.js LTS](https://nodejs.org) and restart the terminal. See `docs/INSTALL_NODE_WINDOWS.md` for Windows steps.

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000**. The frontend proxies `/api` to `http://localhost:8000`.

### Optional: Email reminders

Create `backend/.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your@gmail.com
```

## Project layout

```
STP/
├── docs/
│   ├── ROADMAP.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   └── PRIORITY_ALGORITHM.md
├── backend/
│   ├── main.py              # FastAPI app, CORS, scheduler
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── priority_algorithm.py
│   ├── ai_task_splitting.py
│   ├── ai_suggestions.py
│   ├── routes/
│   │   ├── tasks.py
│   │   ├── reminders.py
│   │   └── analytics.py
│   └── services/
│       ├── task_service.py
│       ├── reminder_service.py
│       └── analytics_service.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── pages/
│   │       ├── Dashboard.jsx
│   │       ├── Tasks.jsx
│   │       └── Analytics.jsx
│   └── ...
└── README.md
```

## API overview

- `GET/POST /api/tasks` — List, create tasks  
- `GET/PATCH/DELETE /api/tasks/{id}` — Get, update, delete task  
- `GET /api/tasks/sections` — Tasks grouped by Do Now / Do Soon / Can Wait  
- `GET /api/tasks/suggest` — Suggested next task  
- `POST /api/tasks/split` — AI split a large task into subtasks  
- `POST /api/reminders` — Create reminder for a task  
- `GET /api/analytics` — Productivity summary and counts  

Interactive docs: **http://localhost:8000/docs**.

## Google Calendar & Classroom (optional)

To link Google and see Calendar events and Classroom assignments in one place (and add them as tasks), see **docs/GOOGLE_INTEGRATION.md**. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `backend/.env` and add the **Google** nav item in the app.

## License

MIT.
