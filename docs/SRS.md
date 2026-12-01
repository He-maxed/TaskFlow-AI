# Software Requirements Specification (SRS)
## TaskFlow AI — Full-Stack Intelligent Task Management Platform

| Field | Value |
| :--- | :--- |
| **Document ID** | SRS-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 1 — Requirements Engineering |
| **Status** | Draft for Stakeholder Approval |

---

## 1. Problem Statement

Individuals and small teams routinely manage overlapping personal and professional tasks across scattered checklists, notes, and calendars. Traditional task managers require users to manually categorize, track, and prioritize every item without intelligent assistance. As backlogs grow, users struggle to distinguish genuinely urgent work from routine items, leading to missed deadlines, poor visibility into workload distribution, and low completion rates.

**TaskFlow AI** addresses this gap by combining structured task management, visual Kanban workflow tracking, and productivity analytics with an automated machine-learning priority recommender (`LOW`, `MEDIUM`, `HIGH`) that assists users while preserving full manual override control.

---

## 2. Project Objectives

1. **Centralized Task Organization:** Provide authenticated users with a private, persistent workspace to create, edit, categorize, schedule, search, filter, and delete tasks.
2. **Visual Workflow Management:** Enable intuitive status progression (`Pending`, `In Progress`, `Completed`) through an interactive three-column Kanban board.
3. **Intelligent Priority Recommendation:** Integrate a FastAI text-classification model exposed via a dedicated Flask microservice to predict task priority (`LOW`, `MEDIUM`, `HIGH`) with confidence scores from task descriptions.
4. **Human-in-the-Loop Control:** Allow users to accept or manually override AI-recommended priorities and persist both prediction metadata and final user-selected priority.
5. **Actionable Productivity Analytics:** Present clear summary metrics covering total, completed, pending, overdue, and priority-segmented tasks.
6. **Production-Ready Engineering Discipline:** Deliver the system within a controlled 6–8 hour core development scope using industry-standard SDLC practices, automated testing, containerization, and CI/CD.

---

## 3. Project Scope

### 3.1 In-Scope Features

- **Module A — Authentication:** User registration, login, logout, session management, password strength validation, and strict user-level task ownership/authorization.
- **Module B — Task Management:** Full CRUD (Create, Read, Update, Delete) for tasks with title, description, deadline, category, status, and priority; search by keyword; filtering by status, priority, category, and deadline/overdue state.
- **Module C — Kanban Board:** Three-column board (`Pending`, `In Progress`, `Completed`) displaying task cards (title, deadline, priority badge, category) with status transition controls.
- **Module D — AI Priority Prediction:** On-demand priority inference when entering or editing a task description; synchronous communication between main backend and ML microservice returning predicted label (`LOW` | `MEDIUM` | `HIGH`) and confidence score; user accept/override workflow; graceful fallback when ML service is unavailable; persistence of prediction results.
- **Module E — Analytics:** Dashboard displaying total tasks, completed tasks, pending tasks, overdue tasks, tasks grouped by priority, and completion/productivity statistics.

### 3.2 Out-of-Scope (Explicitly Excluded)

- Team collaboration, shared workspaces, real-time multi-user editing, or role-based enterprise hierarchies.
- Third-party calendar/email integrations (Google Calendar, Outlook, Slack, email reminders).
- Recurring task scheduling or subtask/dependency trees.
- Mobile native applications (iOS/Android).
- Overengineered infrastructure such as React SPA rewrites, Kubernetes orchestration, Redis caching, or Celery async task queues.
- Production-scale training on proprietary enterprise datasets (ML uses a controlled synthetic/public demonstration dataset with transparent evaluation metrics).

---

## 4. Target Users

- **Primary User (Individual Knowledge Worker / Developer / Student):** Manages personal or project tasks, tracks deadlines, organizes work on a Kanban board, and uses AI priority suggestions to triage incoming work quickly.

---

## 5. Functional Requirements

### 5.1 Module A: Authentication & Access Control

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-AUTH-01** | The system shall allow new users to register with a unique username, email address, and validated password. | Must Have |
| **FR-AUTH-02** | The system shall enforce password complexity and minimum length validation rules during registration. | Must Have |
| **FR-AUTH-03** | The system shall authenticate registered users via login credentials and establish a secure server-side session. | Must Have |
| **FR-AUTH-04** | The system shall allow authenticated users to log out and terminate their active session. | Must Have |
| **FR-AUTH-05** | The system shall restrict all task, Kanban, prediction, and analytics operations to authenticated users and isolate data so users can only view or modify their own tasks. | Must Have |

### 5.2 Module B: Task Management

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-TASK-01** | Authenticated users shall be able to create a task with a title, description, optional/required deadline, category, status (default `Pending`), and priority. | Must Have |
| **FR-TASK-02** | Authenticated users shall be able to view a list and detailed view of their tasks. | Must Have |
| **FR-TASK-03** | Authenticated users shall be able to edit any field of their existing tasks. | Must Have |
| **FR-TASK-04** | Authenticated users shall be able to delete their own tasks with confirmation. | Must Have |
| **FR-TASK-05** | The system shall allow users to assign tasks to predefined or user-managed categories. | Must Have |
| **FR-TASK-06** | The system shall support searching tasks by title or description keywords. | Must Have |
| **FR-TASK-07** | The system shall support filtering tasks by status, priority, category, and overdue state. | Must Have |
| **FR-TASK-08** | The system shall validate task inputs (e.g., non-empty title, valid status/priority enums, valid deadline format). | Must Have |

### 5.3 Module C: Kanban Board

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-KANBAN-01** | The system shall render a Kanban board organized into three columns: `Pending`, `In Progress`, and `Completed`. | Must Have |
| **FR-KANBAN-02** | Each Kanban card shall display at minimum the task title, deadline (with overdue visual indicator if applicable), category, and priority badge. | Must Have |
| **FR-KANBAN-03** | Users shall be able to update a task's status directly from the Kanban board (e.g., drag-and-drop and/or accessible status action controls) and persist the change immediately. | Must Have |

### 5.4 Module D: AI Priority Prediction

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-AI-01** | When a user provides a task description and requests AI priority prediction, the main backend shall forward the description text to the ML microservice. | Must Have |
| **FR-AI-02** | The ML microservice shall load the trained FastAI text classification model and return a predicted priority (`LOW`, `MEDIUM`, or `HIGH`) along with a numerical confidence score. | Must Have |
| **FR-AI-03** | The UI shall display the AI-predicted priority and confidence score to the user prior to or during task saving. | Must Have |
| **FR-AI-04** | The user shall be able to accept the AI recommendation or manually override the final task priority. | Must Have |
| **FR-AI-05** | The system shall persist the final selected priority as well as the AI prediction record (predicted label, confidence score, and whether the user overrode the suggestion) in PostgreSQL. | Must Have |
| **FR-AI-06** | The ML microservice shall expose health-check and model-metadata endpoints for monitoring and verification. | Must Have |
| **FR-AI-07** | If the ML microservice is unreachable, times out, or returns an invalid payload, the main backend shall handle the failure gracefully, inform the user, and allow manual priority selection without blocking task creation or editing. | Must Have |

### 5.5 Module E: Productivity Analytics

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-ANL-01** | The system shall compute and display total tasks owned by the authenticated user. | Must Have |
| **FR-ANL-02** | The system shall compute and display counts for `Completed`, `Pending`, and `In Progress` tasks. | Must Have |
| **FR-ANL-03** | The system shall compute and display the count of overdue tasks (tasks with a deadline earlier than the current timestamp and status not equal to `Completed`). | Must Have |
| **FR-ANL-04** | The system shall display task distribution grouped by priority (`LOW`, `MEDIUM`, `HIGH`). | Must Have |
| **FR-ANL-05** | The system shall display productivity statistics such as completion rate percentage and AI prediction acceptance/override summary. | Should Have |

---

## 6. Non-Functional Requirements

| Category | ID | Requirement |
| :--- | :--- | :--- |
| **Performance** | **NFR-PERF-01** | Standard web page loads and CRUD operations shall complete within 500 ms under normal local/containerized load. |
| **Performance** | **NFR-PERF-02** | AI priority inference requests shall complete within 2 seconds; the main backend shall enforce an explicit HTTP timeout (e.g., 3–5 seconds) when calling the ML service. |
| **Security** | **NFR-SEC-01** | Passwords shall be hashed using Django's standard secure password hashers (PBKDF2/Argon2); plaintext passwords shall never be stored or logged. |
| **Security** | **NFR-SEC-02** | All state-changing web requests shall enforce CSRF protection; secrets and credentials shall be loaded exclusively from environment variables. |
| **Security** | **NFR-SEC-03** | Strict object-level authorization checks shall prevent IDOR (Insecure Direct Object Reference) access to another user's tasks. |
| **Reliability** | **NFR-REL-01** | Core task management shall remain 100% operational even if the Flask ML microservice is offline or degraded. |
| **Usability** | **NFR-USE-01** | The UI shall use responsive Bootstrap 5 layouts usable across desktop and mobile viewports with clear feedback messages. |
| **Maintainability** | **NFR-MNT-01** | Code shall adhere to PEP 8 / Ruff linting rules, modular separation of concerns, structured logging, and documented test coverage. |
| **Portability** | **NFR-PRT-01** | The complete multi-service stack (Django, Flask ML, PostgreSQL) shall run reproducibly via Docker and Docker Compose. |

---

## 7. User Stories & Acceptance Criteria

### US-01: User Registration & Authentication
- **As a** new user, **I want to** register an account and log in securely **so that** my tasks and analytics remain private to me.
- **Acceptance Criteria:**
  - **Given** an unauthenticated visitor on the registration page, **when** they submit a valid unique username, email, and compliant password, **then** an account is created, they are authenticated (or redirected to login), and invalid/weak passwords show clear validation errors.
  - **Given** an unauthenticated user requesting a protected task or analytics route, **when** the request is processed, **then** access is denied and the user is redirected to the login page (or receives HTTP 401/403 on API routes).

### US-02: Task Lifecycle Management (CRUD)
- **As an** authenticated user, **I want to** create, view, edit, and delete tasks with deadlines and categories **so that** I can maintain an accurate list of my commitments.
- **Acceptance Criteria:**
  - **Given** an authenticated user, **when** they submit a valid task form with title, description, category, deadline, status, and priority, **then** the task is saved to PostgreSQL and visible in their task list.
  - **Given** an existing task owned by User A, **when** User B attempts to view, edit, or delete that task, **then** the system rejects the request (HTTP 403/404) without modifying data.

### US-03: Search & Filtering
- **As an** authenticated user, **I want to** search tasks by keyword and filter by status, priority, category, and overdue state **so that** I can locate specific work items quickly.
- **Acceptance Criteria:**
  - **Given** a user with multiple tasks across categories and priorities, **when** they enter a keyword or select filter criteria, **then** only matching tasks owned by that user are displayed.

### US-04: Kanban Board Workflow
- **As an** authenticated user, **I want to** view and update my tasks across `Pending`, `In Progress`, and `Completed` columns **so that** I can track execution flow visually.
- **Acceptance Criteria:**
  - **Given** tasks in different statuses, **when** the user opens the Kanban board, **then** each task appears in the column matching its current status with its deadline and priority visible.
  - **Given** a task card in `Pending`, **when** the user moves or transitions it to `In Progress`, **then** the status updates in PostgreSQL and persists across page reloads.

### US-05: AI Priority Prediction & Manual Override
- **As an** authenticated user, **I want to** get an AI-suggested priority (`LOW`, `MEDIUM`, `HIGH`) from my task description and optionally override it **so that** I can triage tasks faster without losing final control.
- **Acceptance Criteria:**
  - **Given** a non-empty task description and a healthy ML service, **when** the user clicks "Predict Priority", **then** the system displays the predicted label (`LOW`, `MEDIUM`, or `HIGH`) and confidence percentage.
  - **Given** an AI prediction of `MEDIUM`, **when** the user changes the priority selector to `HIGH` and saves the task, **then** the task is saved with `HIGH` priority and the prediction log records both the AI suggestion (`MEDIUM`) and the manual override flag.
  - **Given** the ML service is stopped or times out, **when** the user requests a prediction, **then** the UI displays a non-blocking warning and allows the user to select a priority manually and save the task.

### US-06: Productivity Analytics
- **As an** authenticated user, **I want to** view summary metrics of my completed, pending, overdue, and priority-grouped tasks **so that** I can evaluate my productivity.
- **Acceptance Criteria:**
  - **Given** an authenticated user with 5 tasks (2 `Completed`, 2 `Pending` where 1 is past deadline, 1 `In Progress`), **when** they open the analytics dashboard, **then** total = 5, completed = 2, pending = 2, overdue = 1, and priority breakdown counts sum accurately to 5.

---

## 8. Assumptions

1. **Demonstration ML Dataset:** Because no proprietary historical enterprise task corpus is provided, the FastAI classifier will be trained on a curated synthetic and/or publicly available labeled text dataset tailored to task urgency/importance cues. Evaluation metrics reported will reflect this controlled dataset and will be explicitly labeled as synthetic/demonstration performance rather than real-world production accuracy.
2. **Single-User Workspace Scope:** Each user operates independently on their own tasks; no multi-tenant team permissions are required.
3. **Environment Availability:** Local development and CI/CD runners have Python 3.11+, PostgreSQL, and Docker/Docker Compose support (or equivalent virtual environments during pre-container phases).
4. **Synchronous ML Invocation:** Task volume per user is moderate, making synchronous HTTP prediction calls with short timeouts sufficient without introducing asynchronous message brokers.

---

## 9. Constraints

1. **Mandatory Technology Stack:** Must use HTML5, CSS3, Bootstrap 5, JavaScript, Django Templates, Python, Django, Django REST Framework, Flask, FastAI, PostgreSQL, Docker, Docker Compose, Pytest, Ruff, and GitHub Actions.
2. **Prohibited Technologies:** Must **not** introduce React, Kubernetes, Redis, Celery, or unnecessary external infrastructure in the TaskFlow AI application stack.
3. **Time-Boxed Scope:** Designed for approximately 6–8 hours of focused implementation (excluding optional cloud hosting setup), requiring disciplined scope control.
4. **Security & Secrets Hygiene:** No credentials, API keys, `.env` files, or large unapproved model binaries may be committed to Git.
5. **Sequential SDLC Governance:** Implementation code cannot begin until Stage 1 (Requirements), Stage 2 (Planning), Stage 3 (Design), and Stage 4 (Environment Setup) are formally completed and approved.

---

## 10. Requirements Traceability Matrix

| Module | Functional Requirements | User Stories |
| :--- | :--- | :--- |
| **A. Authentication** | FR-AUTH-01 to FR-AUTH-05 | US-01 |
| **B. Task Management** | FR-TASK-01 to FR-TASK-08 | US-02, US-03 |
| **C. Kanban Board** | FR-KANBAN-01 to FR-KANBAN-03 | US-04 |
| **D. AI Priority Prediction** | FR-AI-01 to FR-AI-07 | US-05 |
| **E. Analytics** | FR-ANL-01 to FR-ANL-05 | US-06 |
