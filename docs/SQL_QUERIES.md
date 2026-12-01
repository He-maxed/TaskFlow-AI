# SQL & Django ORM Query Reference (`docs/SQL_QUERIES.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | SQL-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 6 — Database Engineering |

All queries target the normalized PostgreSQL schema (`auth_user`, `tasks_category`, `tasks_task`, `tasks_prioritypredictionlog`).

---

## 1. Basic CRUD (`SELECT`, `INSERT`, `UPDATE`, `DELETE`)

### 1.1 `SELECT` — User's Pending High-Priority Tasks
```sql
SELECT id, title, deadline, status, priority
FROM tasks_task
WHERE user_id = 1 AND status = 'PENDING' AND priority = 'HIGH'
ORDER BY deadline ASC NULLS LAST;
```
**Django ORM:**
```python
Task.objects.filter(user_id=1, status=Task.Status.PENDING, priority=Task.Priority.HIGH).order_by("deadline")
```

### 1.2 `INSERT` — Create Task
```sql
INSERT INTO tasks_task (
    user_id, category_id, title, description, deadline, status, priority,
    ai_predicted_priority, ai_confidence, ai_overridden, created_at, updated_at
) VALUES (
    1, 2, 'Patch SSL certificate', 'Renew expiring certificate before outage',
    '2026-12-02 18:00:00+00', 'PENDING', 'HIGH', 'HIGH', 0.94, FALSE, NOW(), NOW()
) RETURNING id;
```
**Django ORM:**
```python
Task.objects.create(user_id=1, category_id=2, title="Patch SSL certificate", ...)
```

### 1.3 `UPDATE` — Move Task Status on Kanban Board
```sql
UPDATE tasks_task SET status = 'IN_PROGRESS', updated_at = NOW() WHERE id = 42 AND user_id = 1;
```
**Django ORM:**
```python
Task.objects.filter(id=42, user_id=1).update(status=Task.Status.IN_PROGRESS, updated_at=timezone.now())
```

### 1.4 `DELETE` — Remove User Task
```sql
DELETE FROM tasks_task WHERE id = 42 AND user_id = 1;
```
**Django ORM:**
```python
Task.objects.filter(id=42, user_id=1).delete()
```

---

## 2. Joins (`INNER JOIN`, `LEFT JOIN`)

### 2.1 `INNER JOIN` — Categorized Tasks
```sql
SELECT t.id, t.title, t.priority, c.name AS category_name, c.color
FROM tasks_task t
INNER JOIN tasks_category c ON t.category_id = c.id
WHERE t.user_id = 1
ORDER BY t.created_at DESC;
```
**Django ORM:** `Task.objects.filter(user_id=1, category__isnull=False).select_related("category")`

### 2.2 `LEFT JOIN` — All Tasks Including Uncategorized
```sql
SELECT t.id, t.title, COALESCE(c.name, 'Uncategorized') AS category_name
FROM tasks_task t
LEFT JOIN tasks_category c ON t.category_id = c.id
WHERE t.user_id = 1;
```
**Django ORM:** `Task.objects.filter(user_id=1).select_related("category")`

---

## 3. Aggregation (`GROUP BY`, `HAVING`, Aggregate Functions)

### 3.1 `GROUP BY` + `COUNT`
```sql
SELECT priority, COUNT(*) AS task_count
FROM tasks_task
WHERE user_id = 1
GROUP BY priority;
```
**Django ORM:** `Task.objects.filter(user_id=1).values("priority").annotate(task_count=Count("id"))`

### 3.2 `GROUP BY` + `HAVING` + `AVG`
```sql
SELECT c.name, COUNT(t.id) AS total_tasks, ROUND(AVG(t.ai_confidence)::numeric, 3) AS avg_confidence
FROM tasks_category c
INNER JOIN tasks_task t ON t.category_id = c.id
WHERE c.user_id = 1
GROUP BY c.id, c.name
HAVING COUNT(t.id) >= 2;
```
**Django ORM:**
```python
Category.objects.filter(user_id=1).annotate(
    total_tasks=Count("tasks"),
    avg_confidence=Avg("tasks__ai_confidence"),
).filter(total_tasks__gte=2)
```

---

## 4. Subqueries, CTEs & Window Functions

### 4.1 Subquery — Users Above Average Overdue Tasks
```sql
SELECT user_id, COUNT(*) AS overdue_count
FROM tasks_task
WHERE deadline < NOW() AND status <> 'COMPLETED'
GROUP BY user_id
HAVING COUNT(*) > (
    SELECT AVG(user_overdue)
    FROM (
        SELECT COUNT(*) AS user_overdue
        FROM tasks_task
        WHERE deadline < NOW() AND status <> 'COMPLETED'
        GROUP BY user_id
    ) sub
);
```

### 4.2 CTE (`WITH`) — User Productivity Summary
```sql
WITH user_summary AS (
    SELECT
        user_id,
        COUNT(*) AS total_tasks,
        COUNT(*) FILTER (WHERE status = 'COMPLETED') AS completed_tasks,
        COUNT(*) FILTER (WHERE deadline < NOW() AND status <> 'COMPLETED') AS overdue_tasks
    FROM tasks_task
    WHERE user_id = 1
    GROUP BY user_id
)
SELECT total_tasks, completed_tasks, overdue_tasks,
    CASE WHEN total_tasks > 0 THEN ROUND((completed_tasks::numeric / total_tasks) * 100, 1) ELSE 0 END AS completion_rate_pct
FROM user_summary;
```
**Django ORM:**
```python
Task.objects.filter(user_id=1).aggregate(
    total=Count("id"),
    completed=Count("id", filter=Q(status=Task.Status.COMPLETED)),
    overdue=Count("id", filter=Q(deadline__lt=timezone.now()) & ~Q(status=Task.Status.COMPLETED)),
)
```

### 4.3 Window Function (`ROW_NUMBER() OVER`) — Latest Prediction per Task
```sql
SELECT task_id, predicted_priority, final_priority, confidence_score, created_at
FROM (
    SELECT
        task_id, predicted_priority, final_priority, confidence_score, created_at,
        ROW_NUMBER() OVER (PARTITION BY task_id ORDER BY created_at DESC) AS rn
    FROM tasks_prioritypredictionlog
    WHERE user_id = 1
) ranked
WHERE rn = 1;
```
**Django ORM:**
```python
PriorityPredictionLog.objects.filter(user_id=1).annotate(
    rn=Window(expression=RowNumber(), partition_by=[F("task_id")], order_by=F("created_at").desc())
).filter(rn=1)
```
