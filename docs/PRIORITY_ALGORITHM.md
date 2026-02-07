# Priority Algorithm (Deadline-Based Urgency)

## Inputs per Task

- **deadline**: Due date/time
- **priority_level**: User-set (low=1, medium=2, high=3)
- **estimated_minutes**: ETA to complete
- **workload**: Count of same-day tasks (optional; can use global workload)

## Score Formula

```
urgency = f(days_until_deadline)   # higher when deadline is closer
importance = map(priority_level)    # 1, 2, 3
time_factor = g(estimated_minutes)  # prefer shorter tasks when tying
priority_score = w1*urgency + w2*importance + w3*time_factor
```

### Urgency (deadline-based)

- **Overdue**: urgency = 100 (max)
- **Today**: urgency = 80
- **1 day**: urgency = 60
- **2–3 days**: urgency = 40
- **4–7 days**: urgency = 25
- **>7 days**: urgency = 10

### Importance

- low = 1, medium = 2, high = 3 (scale 0–3 or normalize to 0–1).

### Time Factor (shortest duration bonus)

- Normalize estimated_minutes to 0–1 (e.g. 0–480 min → 1 for 0 min, 0 for 480 min).
- Shorter tasks get a small bonus so "next best task" can favor quick wins.

### Weights (tunable)

- w1 = 0.6 (urgency)
- w2 = 0.3 (importance)
- w3 = 0.1 (time factor)

## Sections

- **Do Now**: priority_score >= 70 OR overdue
- **Do Soon**: 40 <= priority_score < 70
- **Can Wait**: priority_score < 40

Tasks are sorted by priority_score descending, then by deadline ascending.
