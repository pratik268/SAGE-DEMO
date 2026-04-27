"""Pydantic models for TaskCanvas."""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field

Status = Literal["todo", "in_progress", "done"]


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    status: Status = "todo"


class TaskPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    status: Status | None = None


class Task(BaseModel):
    id: int
    title: str
    status: Status
    created_at: str
