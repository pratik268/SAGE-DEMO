"""Task CRUD endpoints."""
from __future__ import annotations
from fastapi import APIRouter, Query

from ..db import get_conn
from ..errors import AppError
from ..models import Task, TaskIn, TaskPatch

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=201)
def create_task(payload: TaskIn) -> Task:
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO tasks(title, status) VALUES (?, ?) RETURNING id, title, status, created_at",
            (payload.title, payload.status),
        )
        row = cur.fetchone()
    return Task(**dict(row))


@router.get("", response_model=list[Task])
def list_tasks(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> list[Task]:
    with get_conn() as c:
        rows = c.execute(
            "SELECT id, title, status, created_at FROM tasks "
            "ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [Task(**dict(r)) for r in rows]


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    with get_conn() as c:
        row = c.execute(
            "SELECT id, title, status, created_at FROM tasks WHERE id=?",
            (task_id,),
        ).fetchone()
    if not row:
        raise AppError(404, "task.not_found", f"task {task_id} not found")
    return Task(**dict(row))


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskPatch) -> Task:
    fields, values = [], []
    if payload.title is not None:
        fields.append("title=?"); values.append(payload.title)
    if payload.status is not None:
        fields.append("status=?"); values.append(payload.status)
    if not fields:
        raise AppError(400, "task.empty_patch", "at least one of title, status must be provided")
    values.append(task_id)
    with get_conn() as c:
        cur = c.execute(
            f"UPDATE tasks SET {', '.join(fields)} WHERE id=? "
            f"RETURNING id, title, status, created_at",
            values,
        )
        row = cur.fetchone()
    if not row:
        raise AppError(404, "task.not_found", f"task {task_id} not found")
    return Task(**dict(row))


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    with get_conn() as c:
        cur = c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        if cur.rowcount == 0:
            raise AppError(404, "task.not_found", f"task {task_id} not found")
