"""TaskCanvas FastAPI app."""
from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI

from .db import init_db
from .errors import AppError, app_error_handler
from .routes.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="TaskCanvas", version="0.1.0", lifespan=lifespan)
app.add_exception_handler(AppError, app_error_handler)
app.include_router(tasks_router)


@app.get("/health")
def health() -> dict:
    return {"ok": True}
