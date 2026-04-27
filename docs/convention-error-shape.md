---
type: convention
status: active
service: taskcanvas
promoted_from: PR-181
---

# Convention · Standard error shape

**Rule:** Every 4xx and 5xx response from a TaskCanvas endpoint MUST conform
to the shape:

```json
{
  "code":       "<short.kebab-case>",
  "message":    "<human readable, no PII>",
  "request_id": "<uuid v4>"
}
```

The `X-Request-Id` header MUST be echoed on the response (using the inbound
header value when present, else a fresh UUID).

**Why:** Discovered during [[PR-181]] — the previous review found two endpoints
returning bare `{"detail": "..."}` from FastAPI's default `HTTPException`,
which made cross-service tracing impossible. We now wrap all errors in
`AppError` and register `app_error_handler`.

**How to apply:** Use `raise AppError(status, code, message)` from
`app/errors.py`. Never use `raise HTTPException(...)` directly — that bypasses
the standard shape.

**Test expectation:** Every new endpoint that has an error path needs at least
one pytest case asserting both `response.status_code` and
`response.json()["code"]`.
