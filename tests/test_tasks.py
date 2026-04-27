from __future__ import annotations
import os
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch) -> TestClient:
    monkeypatch.setenv("TASKCANVAS_DB", str(tmp_path / "t.db"))
    from app.main import app
    with TestClient(app) as c:
        yield c


def test_create_then_get(client):
    r = client.post("/tasks", json={"title": "first"})
    assert r.status_code == 201
    tid = r.json()["id"]
    r = client.get(f"/tasks/{tid}")
    assert r.status_code == 200
    assert r.json()["title"] == "first"


def test_list_pagination(client):
    for i in range(3):
        client.post("/tasks", json={"title": f"t{i}"})
    r = client.get("/tasks", params={"limit": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_delete_unknown_returns_standard_error_shape(client):
    r = client.delete("/tasks/9999")
    assert r.status_code == 404
    body = r.json()
    assert body["code"] == "task.not_found"
    assert "request_id" in body
