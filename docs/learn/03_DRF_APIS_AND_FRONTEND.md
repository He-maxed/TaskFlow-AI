# Chapter 3: DRF REST APIs, HTML5, CSS3, Bootstrap 5 & JavaScript

TaskFlow AI uses two ways to talk between the browser and Django:
1. **Server-Rendered HTML Pages (Django Templates + Bootstrap 5):** Django builds complete HTML pages on the server and returns them on `GET`.
2. **AJAX / JSON API Calls (`fetch()` + Django REST Framework):** JavaScript inside an already-loaded page sends small JSON requests in the background without reloading the whole page (used for **AI Priority Prediction** and **Kanban Drag-and-Drop**).

---

## 1. HTML5, Django Templates & Bootstrap 5

### Template Inheritance (`django_backend/templates/base.html`)
Instead of copying the `<nav>` bar and `<footer>` into every page:
- `base.html` defines the outer skeleton and empty holes called **blocks**:
  ```html
  <title>{% block title %}TaskFlow AI{% endblock %}</title>
  ...
  {% block content %}{% endblock %}
  ...
  {% block scripts %}{% endblock %}
  ```
- Child templates like `templates/tasks/task_form.html` start with `{% extends "base.html" %}` and fill in `{% block content %}...{% endblock %}`.

### Key Template Syntax (Looks Like Python!)
- `{{ variable }}` — prints a value and **auto-escapes HTML** (`<script>` becomes `&lt;script&gt;`, protecting against XSS attacks!).
- `{% if user.is_authenticated %} ... {% else %} ... {% endif %}` — conditional HTML.
- `{% for task in tasks %} ... {% endfor %}` — loops over QuerySets.
- `{% url 'tasks:task_detail' task.pk %}` — builds `/tasks/5/` dynamically.
- `{% static 'css/app.css' %}` — points to `/static/css/app.css`.
- `{% csrf_token %}` — inserts the hidden anti-CSRF input required by Django on every `<form method="post">`.

### Bootstrap 5 & Custom CSS (`django_backend/static/css/app.css`)
- **Bootstrap 5** (loaded from CDN in `base.html`) gives responsive layouts and components via CSS classes—no custom layout code needed:
  - Grid: `row`, `col-md-4` (3 equal Kanban columns on desktop, stacked on mobile).
  - Components: `navbar`, `card`, `badge`, `btn btn-primary`, `alert alert-info`, `form-control`.
- `static/css/app.css` adds TaskFlow AI polish on top: hover shadow on `.kanban-card`, highlight border `.drag-over` when dragging a card over a column, and `.kanban-items` min-height.

---

## 2. JavaScript Crash Course (For Python Developers)

JavaScript runs **inside the user's browser**, not on your Python server. Here is a quick Python-to-JS translation:

| Python | JavaScript (in `kanban.js` / `priority_predict.js`) |
| :--- | :--- |
| `x = 1` / `MAX = 10` | `let x = 1;` / `const MAX = 10;` |
| `def add(a, b): return a + b` | `function add(a, b) { return a + b; }` or `(a, b) => a + b` |
| `f"Value: {x}"` | `` `Value: ${x}` `` (backticks!) |
| `None` | `null` or `undefined` |
| `json.dumps(obj)` / `json.loads(s)` | `JSON.stringify(obj)` / `await response.json()` |
| `requests.post(url, json=data)` | `await fetch(url, { method: "POST", body: JSON.stringify(data) })` |

### The DOM (Document Object Model)
The browser parses HTML into an object tree you query and modify from JS:
- `document.addEventListener("DOMContentLoaded", () => { ... })`: Waits until HTML elements exist before attaching click/drag listeners.
- `document.getElementById("predictPriorityBtn")`: Finds an element by `id="..."`.
- `document.querySelector('meta[name="csrf-token"]')?.getAttribute("content")`: Reads the CSRF token injected into `base.html`'s `<head>` so JS `fetch()` requests pass Django's CSRF check!

---

## 3. Walking Through Our Two JavaScript Modules

### A. AI Priority Prediction (`django_backend/static/js/priority_predict.js`)
When you click **"Predict Priority with AI"** on the task form:
1. JS reads `#id_description` text and checks it isn't empty.
2. Disables the button (`predictBtn.disabled = true`) and calls `fetch(predictBtn.dataset.predictUrl, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken }, body: JSON.stringify({ description }) })`.
3. Django replies with JSON like `{"available": true, "predicted_priority": "HIGH", "confidence": 0.9998}`.
4. JS sets the visible `<select id="id_priority">` to `"HIGH"` **and** fills hidden form fields (`id_ai_predicted_priority`, `id_ai_confidence`, `id_ai_model_version`).
5. You can still change the Priority dropdown manually! When you finally click **Save**, Django compares `predicted_priority` vs your final `priority` to detect whether you overrode the AI.

### B. Drag-and-Drop Kanban (`django_backend/static/js/kanban.js`)
1. HTML cards have `draggable="true"` and `data-update-url="/api/tasks/5/"`.
2. Browser fires `dragstart` -> JS remembers `draggedCard`.
3. Hovering a column fires `dragover` (`event.preventDefault()` tells the browser "dropping is allowed here") and adds CSS class `.drag-over`.
4. Dropping moves the card DOM node to the new column immediately (**optimistic UI**), updates the column count badges, and sends `PATCH /api/tasks/5/` with `{"status": "IN_PROGRESS"}`.
5. If the `PATCH` fails (`!response.ok`), JS puts `draggedCard` back into `previousParent` and displays an error alert!

---

## 4. Django REST Framework (DRF) Backend (`tasks/serializers.py` & `api_views.py`)

Standard Django Views render HTML. **DRF** builds JSON APIs cleanly:

1. **Serializers (`tasks/serializers.py`):** Like `ModelForm`, but converts between Python/Django `Task` model objects and JSON dictionaries (`TaskSerializer`).
   - `read_only_fields` prevents clients from forging `id`, `created_at`, or `ai_overridden`.
   - `validate_category()` ensures a user can't attach someone else's category ID via raw API calls!
2. **`TaskViewSet` (`tasks/api_views.py`):**
   One 25-line class + `DefaultRouter()` in `tasks/urls.py` automatically creates:
   - `GET /api/tasks/` (list + filter)
   - `POST /api/tasks/` (create)
   - `GET /api/tasks/{id}/` (retrieve)
   - `PATCH /api/tasks/{id}/` (partial update—used by Kanban!)
   - `DELETE /api/tasks/{id}/` (delete)
   Because `get_queryset()` filters by `user=self.request.user` and `permission_classes = [IsAuthenticated]`, every endpoint enforces login and per-user data isolation.
3. **`PredictPriorityAPIView` & `AnalyticsAPIView` (`APIView`):**
   Custom endpoints for `POST /api/predict-priority/` (proxies to Flask ML) and `GET /api/analytics/` (returns JSON metrics).

---

**Next:** [Chapter 4: Flask Microservice & FastAI Machine Learning ->](04_FLASK_AND_FASTAI_ML.md)
