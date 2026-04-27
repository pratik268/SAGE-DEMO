# TaskCanvas

A small task-tracking API used as the **target repository** for SAGE end-to-end demos.

This repo intentionally contains:

- A working FastAPI + SQLite app (real code — runs locally).
- A pending **improvement PR** described in `.sage-pr/`.
- A SAGE context bundle in `.sage-context/` (ticket, ADR, convention, prior review).

When the SAGE dashboard's **Run Demo PR** button fires, it reads the diff
from `.sage-pr/CHANGES.diff` and the context from `.sage-context/`, runs the
multi-agent panel, and writes a review note into the vault.

## Run locally

```bash
cd demo/repo/taskcanvas
pip install -r requirements.txt
uvicorn app.main:app --reload
# → http://127.0.0.1:8000/docs
```

## Layout

```
taskcanvas/
  app/
    main.py            # FastAPI app + lifespan (DB init)
    db.py              # SQLite connection + WAL mode (per ADR-001)
    models.py          # Pydantic models
    errors.py          # Standard error shape (per CONVENTION-error-shape)
    routes/
      tasks.py         # GET/POST/PATCH/DELETE /tasks
  tests/
    test_tasks.py      # CRUD coverage
  requirements.txt
  README.md
```

## Endpoints (current)

- `POST   /tasks`          — create
- `GET    /tasks`          — list (paginated)
- `GET    /tasks/{id}`     — fetch
- `PATCH  /tasks/{id}`     — update title / status
- `DELETE /tasks/{id}`     — delete

The pending PR adds **labels** (many-to-many) and a label-filtered list endpoint.

---

## Automated PR Review with SAGE

This repo uses [SAGE — Semantic Agentic Git Examiner](https://github.com/pratik268/SAGE)
for AI-powered code review on every pull request.

When a PR is opened or updated, SAGE fires a panel of specialist agents:
- **Product Owner** — checks acceptance criteria coverage
- **Architecture** — validates against past decisions and conventions
- **Test Coverage** — maps changed symbols to test files
- **Security** — OWASP / injection scan

The review is posted as a PR comment. To enable it in your fork:
1. Add `ANTHROPIC_API_KEY` to repository secrets.
2. The `GITHUB_TOKEN` is provided automatically by Actions.
