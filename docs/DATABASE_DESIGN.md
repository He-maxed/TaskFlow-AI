# Database Design (`docs/DATABASE_DESIGN.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | DB-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 3 — System Design |

---

## 1. Entity-Relationship (ER) Diagram

```text
auth_user (1) ----< (N) tasks_category (0..1) ----< (N) tasks_task (1) ----< (N) tasks_prioritypredictionlog
    |                                                      ^                             ^
    +------------------ (1:N) -----------------------------+-----------------------------+
```

- **`auth_user`:** `id (PK)`, `username (UNIQUE)`, `email`, `password`, `date_joined`
- **`tasks_category`:** `id (PK)`, `user_id (FK -> auth_user)`, `name`, `color`, `created_at`, `UNIQUE(user_id, name)`
- **`tasks_task`:** `id (PK)`, `user_id (FK)`, `category_id (FK, NULL)`, `title`, `description`, `deadline`, `status`, `priority`, `ai_predicted_priority`, `ai_confidence`, `ai_overridden`, `created_at`, `updated_at`
- **`tasks_prioritypredictionlog`:** `id (PK)`, `task_id (FK)`, `user_id (FK)`, `input_description`, `predicted_priority`, `confidence_score`, `final_priority`, `was_overridden`, `model_version`, `created_at`

---

## 2. Indexes & Constraints

- `idx_task_user_status` on `(user_id, status)`
- `idx_task_user_priority` on `(user_id, priority)`
- `idx_task_user_deadline` on `(user_id, deadline)`
- `unique_category_per_user` on `(user_id, name)`
- `idx_predlog_user_created` on `(user_id, created_at)`
