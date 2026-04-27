---
type: review
pr_id: TASK-181
status: approved
service: taskcanvas
created: 2026-04-04T11:22:00Z
---

# Prior review · TASK-181 · Standardize error responses

Ticket: [[TASK-181]] · Service: [[taskcanvas]] · Overall: **approve**

## Summary

Wrapped every 4xx/5xx response in `AppError` and registered `app_error_handler`
so all errors share the `{code, message, request_id}` envelope. Promoted to
`Conventions/error-shape`.

## Acceptance Criteria Coverage

| AC | Status | Evidence | Tests |
|----|--------|----------|-------|
| AC-1 All 4xx/5xx use the new shape | satisfied | `app/errors.py`, all `routes/*.py` | `tests/test_errors.py` |
| AC-2 X-Request-Id echoed on response | satisfied | `app/errors.py` | `tests/test_errors.py` |

## Architecture findings

- **[info]** `foreign_keys=ON` pragma must be applied at every connection — see [[ADR-001]]. Any FK constraint added in a future PR depends on it.
- **[warn]** Two endpoints (`POST /tasks`, `DELETE /tasks/{id}`) had been raising `HTTPException` directly, bypassing the new shape. Fixed in this PR. Reviewers: please flag this in any future endpoint additions.

## Test coverage

- Every endpoint with an error branch now has at least one pytest case asserting both status and `code`.

## Conventions promoted

- `Conventions/error-shape` — see [[convention-error-shape]].
