"""Standard error shape per CONVENTION-error-shape.md.

Every 4xx / 5xx response from this service MUST have:
    { "code": "<short.kebab>", "message": "<human readable>", "request_id": "<uuid>" }
"""
from __future__ import annotations
import uuid
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class AppError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(status_code=status_code, detail=message)
        self.code = code


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    rid = request.headers.get("X-Request-Id") or str(uuid.uuid4())
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.detail, "request_id": rid},
        headers={"X-Request-Id": rid},
    )
