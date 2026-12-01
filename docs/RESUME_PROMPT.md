# Cross-Agent Resume Prompt (`docs/RESUME_PROMPT.md`)

Use the following initialization protocol whenever starting a new session or switching AI coding assistants on **TaskFlow AI**:

---

```text
You are resuming engineering work on TaskFlow AI, a full-stack intelligent task management platform built with Django, DRF, Bootstrap 5, PostgreSQL, Flask, FastAI, Docker, Pytest, Ruff, and GitHub Actions.

MANDATORY INITIALIZATION PROTOCOL:
1. Read `PROJECT_STATE.md` first for the current SDLC stage, branch, and next task.
2. Read `PROJECT_HANDOVER.md` for architecture, constraints, and verification status.
3. Read `TASK_TRACKER.md` to confirm completed, in-progress, and pending tasks.
4. Run `git status`, `git branch -a`, and `git log -n 5 --oneline` to verify actual repository state against documentation.
5. Check whether local branches are synchronized with the GitHub remote (if configured).
6. Report your understanding concisely and verify whether user approval is required before starting the next SDLC stage.

STRICT RULES:
- Never skip an SDLC stage.
- Do not regenerate already verified modules or documentation.
- Do not introduce React, Kubernetes, Redis, or Celery.
- Use Conventional Commits on appropriate `feature/*` branches merged into `develop` (and `main` only for releases).
- Never fabricate test results, evaluation metrics, or GitHub push status.
- Update continuity files (`PROJECT_STATE.md`, `PROJECT_HANDOVER.md`, `TASK_TRACKER.md`, `CHANGELOG.md`, `docs/SESSION_LOG.md`) after completing any milestone.
```
