# Chapter 1: Web Fundamentals & Django From Scratch

If you only know Python scripts (`.py` files that run from top to bottom and exit), web development introduces one key shift: **a web server is a long-running `while True` loop waiting for network requests.**

---

## 1. How HTTP Works (Before Any Framework)

When a user clicks a button in a browser, the browser sends an **HTTP Request** (plain text over TCP) to a server, and the server sends back an **HTTP Response**.

### HTTP Methods Used in TaskFlow AI
- `GET`: Read data without modifying anything (e.g., open `/tasks/` or `/analytics/`).
- `POST`: Send data to create/change something or log in (e.g., submit `/tasks/create/` or `/accounts/login/`).
- `PATCH`: Partially update an existing record (e.g., drag a Kanban card to change only its `status` via `PATCH /api/tasks/5/`).
- `DELETE`: Remove a record (used by DRF `TaskViewSet` at `/api/tasks/5/`).

### HTTP Status Codes You Will See in Code
| Code | Meaning | Example in TaskFlow AI |
| :--- | :--- | :--- |
| `200 OK` | Success | Page rendered or JSON prediction returned |
| `302 Found` | Redirect to another URL | After login, Django sends you to `/` (`tasks:task_list`) |
| `400 Bad Request` | Client sent invalid input | Empty description sent to `/predict-priority` |
| `403 Forbidden` | Valid login missing or bad CSRF token | Submitting a form without `{% csrf_token %}` |
| `404 Not Found` | Resource missing or belongs to another user | `get_object_or_404(Task, pk=pk, user=request.user)` |
| `503 Service Unavailable` | Dependency down | Flask ML service unreachable or model not loaded |

### Cookies, Sessions & CSRF (Crucial Security Concepts)
HTTP is **stateless**—the server forgets who you are between two requests.
1. **Sessions:** When you log in (`django.contrib.auth.login(request, user)`), Django generates a random string (e.g. `sessionid=abc123`), saves `abc123 -> user_id=1` in the database (`django_session` table), and tells your browser via `Set-Cookie` to attach `sessionid=abc123` on every future request.
2. **CSRF (Cross-Site Request Forgery):** Because browsers automatically attach cookies on requests, a malicious website could try submitting a hidden form to `yourapp.com/tasks/1/delete/`. Django prevents this by requiring a secret `csrfmiddlewaretoken` inside every `POST` form (`{% csrf_token %}`) and `X-CSRFToken` header on JavaScript `fetch()` calls.

---

## 2. Python Tooling in This Project

- **Virtual Environment (`.venv/`):** An isolated copy of Python + packages so TaskFlow AI's Django `5.1.15` doesn't clash with other projects on your computer.
- **`requirements.txt`:** Exact list of packages to install with `pip install -r requirements.txt`.
- **`.env` & `python-dotenv`:** Keeps secrets (`DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`) OUT of Python source code and Git. In `django_backend/config/settings.py`:
  ```python
  load_dotenv(PROJECT_ROOT / ".env")
  SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-insecure-key-for-local-testing-only")
  ```
  `.env.example` shows what variables exist (safe to commit); `.env` holds your real values (listed in `.gitignore` so Git never tracks it).

---

## 3. Inside `django_backend/`: Project vs Apps

Django splits a codebase into:
- **1 Project Configuration folder (`django_backend/config/`):** Global settings, root URLs, WSGI entrypoint.
- **Multiple Apps (`accounts/`, `tasks/`):** Self-contained feature modules.

### Entry Point: `django_backend/manage.py`
A small CLI helper that tells Django where settings live (`DJANGO_SETTINGS_MODULE="config.settings"`) and lets you run commands:
- `python django_backend/manage.py migrate` — creates database tables.
- `python django_backend/manage.py runserver` — local dev HTTP server.
- `python django_backend/manage.py collectstatic` — copies CSS/JS into `staticfiles/` for production serving.

### Configuration: `django_backend/config/settings.py`
Think of `settings.py` as one giant config module read at startup:
- `INSTALLED_APPS`: Registers Django built-ins (`auth`, `sessions`, `admin`), third-party `rest_framework`, and our apps `accounts` and `tasks`.
- `MIDDLEWARE`: A pipeline of wrappers that every request passes through *before* reaching your Python function, and every response passes back through *after*:
  1. `SecurityMiddleware` -> security headers.
  2. `WhiteNoiseMiddleware` -> serves `/static/css/app.css` and `/static/js/*.js` fast without needing Nginx.
  3. `SessionMiddleware` -> attaches `request.session`.
  4. `CsrfViewMiddleware` -> verifies CSRF tokens on `POST`/`PATCH`/`DELETE`.
  5. `AuthenticationMiddleware` -> looks up `sessionid` and attaches `request.user` to `request`!
  6. `XFrameOptionsMiddleware` -> blocks `<iframe>` embedding in production (disabled only when `ALLOW_IFRAME=1` for AI Studio preview).
- `DATABASES`: Reads `DB_ENGINE`. Uses **PostgreSQL** in Docker/production (`psycopg`) or **SQLite** in tests/desktop builds.
- `AUTH_PASSWORD_VALIDATORS`: Rejects weak passwords (< 8 chars, `"password"`, numeric-only) automatically.

---

## 4. URL Routing (`urls.py`)

When a request arrives for `/tasks/42/edit/`, Django checks `django_backend/config/urls.py`:
```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("accounts/", include("accounts.urls")),
    path("", include("tasks.urls")),
]
```
`include("tasks.urls")` strips nothing (`""`) and searches `django_backend/tasks/urls.py`:
```python
app_name = "tasks"
urlpatterns = [
    path("", task_list_view, name="task_list"),
    path("tasks/<int:pk>/edit/", task_edit_view, name="task_edit"),
    ...
]
```
Notice `<int:pk>`: Django extracts `42` as an integer and calls `task_edit_view(request, pk=42)`. And `name="task_edit"` lets Python (`redirect("tasks:task_detail", pk=task.pk)`) and HTML (`{% url 'tasks:task_edit' task.pk %}`) generate URLs without hardcoding strings!

---

## 5. Views, Decorators & Forms (`accounts/` and `tasks/`)

A **View** is just a Python function taking `request` and returning an `HttpResponse`:

### Authentication (`django_backend/accounts/`)
- `accounts/forms.py`:
  - `RegisterForm` inherits Django's `UserCreationForm` (which hashes passwords with PBKDF2—never plain text!) and adds custom `clean_email()` validation rejecting duplicate emails case-insensitively (`User.objects.filter(email__iexact=email).exists()`).
- `accounts/views.py`:
  - `register_view(request)`: On `GET`, shows empty form; on `POST`, validates `RegisterForm(request.POST)`, saves user, calls `login(request, user)`, adds a flash message (`messages.success(...)`), and redirects to `tasks:task_list`.
  - `TaskFlowLoginView` & `TaskFlowLogoutView`: Built-in Django class-based views wired to Bootstrap-styled templates.

### Task Views (`django_backend/tasks/views.py`)
Look at these four patterns used throughout `tasks/views.py`:
1. **`@login_required`:** Decorator placed above views. If `request.user.is_authenticated` is `False`, Django automatically redirects to `LOGIN_URL` (`/accounts/login/?next=...`).
2. **Tenant Isolation (`user=request.user`):**
   ```python
   task = get_object_or_404(Task, pk=pk, user=request.user)
   ```
   Even if user Bob guesses Alice's task ID (`/tasks/5/edit/`), filtering by `user=request.user` returns `404 Not Found`. Never query `Task.objects.get(pk=pk)` without checking `user=request.user`!
3. **Django ModelForms (`tasks/forms.py`):**
   `TaskForm` automatically generates HTML `<input>` / `<select>` tags with Bootstrap classes (`form-control`, `form-select`), validates `deadline` date formats, scopes the `category` dropdown strictly to `Category.objects.filter(user=user)`, and exposes hidden fields (`ai_predicted_priority`, `ai_confidence`, `ai_model_version`) populated by JavaScript.
4. **Atomic Transactions (`with transaction.atomic():`):**
   In `_save_task_with_prediction_log()`, saving the `Task` and inserting its `PriorityPredictionLog` happen inside a single database transaction—either **both** succeed or **neither** is saved if an error occurs.
5. **`@require_POST` for Deletes:**
   `task_delete_view` rejects `GET` requests (`405 Method Not Allowed`) so accidentally prefetching a link can never delete data.

---

## 6. How Django Runs in Production (`WSGI` & `Gunicorn`)

Django's `manage.py runserver` is single-threaded and only for local coding.
In `django_backend/Dockerfile` and `server.ts`, Django runs behind **Gunicorn** using **WSGI** (`django_backend/config/wsgi.py`):
- **WSGI (Web Server Gateway Interface):** A standard Python function contract `application(environ, start_response)` that lets any web server (`Gunicorn`, `Werkzeug` in `desktop_launcher.py`) run any Python web framework (`Django` or `Flask`).
- **Workers vs Threads:** Each worker is a separate OS process; `--workers 1 --threads 4` handles 4 concurrent requests inside 1 process to stay lightweight inside 4 GB RAM containers.

---

**Next:** [Chapter 2: Databases, PostgreSQL, SQL & Django ORM ->](02_DATABASE_SQL_AND_DJANGO_ORM.md)
