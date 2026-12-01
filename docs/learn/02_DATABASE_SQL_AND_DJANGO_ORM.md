# Chapter 2: Databases, PostgreSQL, SQL & Django ORM

In pure Python you store objects in lists or dicts in RAM. In a web app, multiple requests arrive concurrently and data must survive restarts—so we use a **Relational Database Management System (RDBMS)**.

---

## 1. Relational Database Concepts (From Python to SQL)

| Python Concept | SQL / Database Equivalent | TaskFlow AI Example |
| :--- | :--- | :--- |
| A `class` (`Task`) | A **Table** (`tasks_task`) | Rows of tasks |
| Class attributes (`title`, `priority`) | **Columns** with strict types | `VARCHAR(200)`, `TIMESTAMPTZ`, `BOOLEAN` |
| An instance (`task = Task(...)`) | A **Row** in the table | One specific task |
| Unique object ID | **Primary Key (`id`)** | Auto-incrementing integer `1, 2, 3...` |
| Reference to another object | **Foreign Key (`user_id`)** | Links each task to a row in `auth_user` |

### SQLite vs PostgreSQL in This Project
- **PostgreSQL (`postgres:16-alpine` in `docker-compose.yml`):** Client-server database built for concurrency, strict types, and production traffic. Django talks to it via the `psycopg` driver.
- **SQLite (`DB_ENGINE=sqlite`):** A single-file database built straight into Python's standard library (`sqlite3`). We use SQLite in automated tests (`pytest`) and the standalone desktop executable (`release_packaging/desktop_launcher.py`) so users don't need to install PostgreSQL just to test or run TaskFlow AI locally.

Because Django's **ORM (Object-Relational Mapper)** generates SQL for both engines automatically, the same `tasks/models.py` works on both PostgreSQL and SQLite!

---

## 2. Reading `django_backend/tasks/models.py` Line by Line

Every subclass of `models.Model` becomes a database table. Let's inspect all three models in TaskFlow AI:

### Model 1: `Category`
- `user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categories")`
  - `on_delete=models.CASCADE`: If a user deletes their account, PostgreSQL automatically deletes all their categories too.
  - `related_name="categories"`: Lets Python do `user.categories.all()` instead of writing a manual query!
- `UniqueConstraint(fields=["user", "name"], name="unique_category_per_user")`: Database-level rule preventing Alice from creating two `"Engineering"` categories, while still allowing Bob to create his own `"Engineering"` category.

### Model 2: `Task`
- **Enums via `models.TextChoices`:**
  - `Status`: `PENDING`, `IN_PROGRESS`, `COMPLETED`
  - `Priority`: `LOW`, `MEDIUM`, `HIGH`
- `category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)`:
  - `on_delete=models.SET_NULL`: If Alice deletes a category, her tasks are **not** deleted—their `category_id` simply becomes `NULL` (`Uncategorized`).
  - `null=True` is for the database (`NULL` allowed); `blank=True` is for Django form validation (field optional).
- **AI Audit Fields on `Task`:**
  - `ai_predicted_priority`, `ai_confidence`, `ai_overridden` (records whether the user accepted or manually changed the ML suggestion).
- **`@property is_overdue`:** Python computed property (`deadline < timezone.now()` while not `COMPLETED`). Notice we always use `django.utils.timezone.now()` instead of Python's naive `datetime.now()` because `USE_TZ = True` stores UTC timestamps cleanly.
- **Database Indexes (`class Meta: indexes = [...]`):**
  - `idx_task_user_status`, `idx_task_user_priority`, `idx_task_user_deadline`
  - An **Index** is like a book's index—PostgreSQL jumps straight to Alice's `PENDING` tasks instead of scanning every row in the table.

### Model 3: `PriorityPredictionLog`
Stores an immutable audit trail every time a task is saved after requesting an AI prediction: `input_description`, `predicted_priority`, `confidence_score`, `final_priority`, `was_overridden`, `model_version`, `created_at`.

---

## 3. Schema Migrations (`migrations/0001_initial.py`)

When you edit `models.py`, PostgreSQL doesn't magically know your table changed. Django tracks schema changes as versioned Python scripts called **migrations**:
1. `python django_backend/manage.py makemigrations` -> compares `models.py` against previous migrations and generates `tasks/migrations/0001_initial.py`.
2. `python django_backend/manage.py migrate` -> executes the SQL `CREATE TABLE` / `ALTER TABLE` statements and records what ran in the `django_migrations` table.

---

## 4. How Django ORM Translates Python to SQL

Let's compare real code in `django_backend/tasks/` with the SQL PostgreSQL actually runs:

### Filtering & Search (`tasks/views.py`: `_apply_task_filters`)
- **Python ORM:**
  ```python
  Task.objects.filter(user=request.user).select_related("category")
  ```
  `select_related("category")` tells SQL to perform an `INNER/LEFT OUTER JOIN` in **one query** instead of querying `Category` once per task row (preventing the classic **N+1 query problem**).

- **OR Conditions with `Q` objects:**
  ```python
  queryset.filter(Q(title__icontains=q) | Q(description__icontains=q))
  ```
  `|` means SQL `OR` (`WHERE title ILIKE '%q%' OR description ILIKE '%q%'`). Passing comma-separated args (`filter(a=1, b=2)`) means `AND`.

### Analytics Aggregations (`tasks/services/analytics.py`)
Look at `get_user_analytics(user)`:
```python
summary = user_tasks.aggregate(
    total=Count("id"),
    completed=Count("id", filter=Q(status=Task.Status.COMPLETED)),
    overdue=Count("id", filter=Q(deadline__lt=now) & ~Q(status=Task.Status.COMPLETED)),
    ...
)
```
Why use `.aggregate(...)` instead of looping over all tasks in Python (`len([t for t in tasks if ...])`)?
- Looping in Python loads every task row over the network into RAM.
- `.aggregate()` asks PostgreSQL to compute **all 8 counts inside a single SQL query** (`SELECT COUNT(...) FILTER (WHERE ...)`), returning just 1 tiny dictionary of numbers!
- Notice `~Q(...)` means SQL `NOT`.

See [`docs/SQL_QUERIES.md`](../SQL_QUERIES.md) and [`docs/DATABASE_DESIGN.md`](../DATABASE_DESIGN.md) for the exact SQL equivalents and Entity-Relationship (ER) diagram!

---

**Next:** [Chapter 3: DRF APIs, HTML/CSS/Bootstrap & JavaScript ->](03_DRF_APIS_AND_FRONTEND.md)
