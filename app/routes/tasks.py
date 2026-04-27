"""Task CRUD endpoints."""
from __future__ import annotations
from fastapi import APIRouter, Query

from ..db import get_conn
from ..errors import AppError
from ..models import Label, LabelIn, Task, TaskIn, TaskPatch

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
    label: list[str] = Query(default=[]),
) -> list[Task]:
    if label:
        placeholders = ",".join("?" * len(label))
        sql = (
            "SELECT t.id, t.title, t.status, t.created_at FROM tasks t "
            f"WHERE t.id IN ("
            "  SELECT tl.task_id FROM task_labels tl "
            "  JOIN labels l ON l.id = tl.label_id "
            f"  WHERE l.name IN ({placeholders}) "
            "  GROUP BY tl.task_id "
            "  HAVING COUNT(DISTINCT l.name) = ? "
            ") "
            "ORDER BY t.id DESC LIMIT ? OFFSET ?"
        )
        params = (*label, len(label), limit, offset)
        with get_conn() as c:
            rows = c.execute(sql, params).fetchall()
        return [Task(**dict(r)) for r in rows]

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


def _ensure_task(c, task_id: int) -> None:
    row = c.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone()
    if not row:
        raise AppError(404, "task.not_found", f"task {task_id} not found")


def _label_names_for_task(c, task_id: int) -> list[str]:
    rows = c.execute(
        "SELECT l.name FROM labels l JOIN task_labels tl ON tl.label_id = l.id "
        "WHERE tl.task_id = ? ORDER BY l.name",
        (task_id,),
    ).fetchall()
    return [r["name"] for r in rows]


@router.post("/{task_id}/labels", response_model=list[str])
def attach_label(task_id: int, payload: LabelIn) -> list[str]:
    with get_conn() as c:
        _ensure_task(c, task_id)
        c.execute("INSERT OR IGNORE INTO labels(name) VALUES (?)", (payload.name,))
        label_id = c.execute(
            "SELECT id FROM labels WHERE name=?", (payload.name,)
        ).fetchone()["id"]
        c.execute(
            "INSERT OR IGNORE INTO task_labels(task_id, label_id) VALUES (?, ?)",
            (task_id, label_id),
        )
        return _label_names_for_task(c, task_id)


@router.delete("/{task_id}/labels/{name}", response_model=list[str])
def detach_label(task_id: int, name: str) -> list[str]:
    with get_conn() as c:
        _ensure_task(c, task_id)
        cur = c.execute(
            "DELETE FROM task_labels "
            "WHERE task_id=? AND label_id IN (SELECT id FROM labels WHERE name=?)",
            (task_id, name),
        )
        if cur.rowcount == 0:
            raise AppError(404, "label.not_attached",
                           f"label '{name}' is not attached to task {task_id}")
        return _label_names_for_task(c, task_id)
