# Database Schema

## ER Diagram (Conceptual)

```
users ──< tasks ──< subtasks
  │         │
  │         └──< reminders
  │
  └──< analytics_events (completion, overdue, etc.)
```

## Tables

### users
| Column     | Type         | Description        |
|------------|--------------|--------------------|
| id         | INTEGER PK   | Auto-increment     |
| email      | TEXT UNIQUE  | Login/notifications|
| name       | TEXT         | Display name       |
| created_at | DATETIME     | Registration time  |

### tasks
| Column          | Type       | Description                          |
|-----------------|------------|--------------------------------------|
| id              | INTEGER PK | Auto-increment                       |
| user_id         | INTEGER FK | → users.id                           |
| title           | TEXT       | Task title                           |
| description     | TEXT       | Optional description                 |
| deadline        | DATETIME   | Due date/time                        |
| priority_level  | TEXT       | low \| medium \| high                |
| category        | TEXT       | e.g. Work, Study, Personal           |
| estimated_minutes| INTEGER   | Estimated time to complete           |
| priority_score  | REAL       | Computed dynamic score               |
| section         | TEXT       | do_now \| do_soon \| can_wait        |
| status          | TEXT       | pending \| in_progress \| completed  |
| parent_task_id  | INTEGER FK | NULL or → tasks.id (for subtasks)    |
| created_at      | DATETIME   |                                      |
| updated_at      | DATETIME   |                                      |
| completed_at    | DATETIME   | When status = completed              |

### subtasks
| Column     | Type       | Description        |
|------------|------------|--------------------|
| id         | INTEGER PK |                    |
| task_id    | INTEGER FK | → tasks.id         |
| title      | TEXT       |                    |
| due_date   | DATE       | Scheduled day      |
| order_idx  | INTEGER    | Order in list      |
| completed  | BOOLEAN    |                    |

### reminders
| Column      | Type       | Description           |
|-------------|------------|-----------------------|
| id          | INTEGER PK |                       |
| task_id     | INTEGER FK | → tasks.id            |
| remind_at   | DATETIME   | When to trigger       |
| sent        | BOOLEAN    | Whether reminder sent  |
| channel     | TEXT       | email \| desktop      |

### analytics_events
| Column     | Type       | Description              |
|------------|------------|--------------------------|
| id         | INTEGER PK |                          |
| user_id    | INTEGER FK | → users.id               |
| event_type | TEXT       | completed \| overdue \| created |
| task_id    | INTEGER FK | Optional                 |
| category   | TEXT       | Optional                 |
| created_at | DATETIME   |                          |
