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


def test_attach_label_creates_and_returns_list(client):
    r = client.post("/tasks", json={"title": "fix login"})
    tid = r.json()["id"]
    r = client.post(f"/tasks/{tid}/labels", json={"name": "bug"})
    assert r.status_code == 200
    assert r.json() == ["bug"]


def test_attach_label_is_idempotent(client):
    r = client.post("/tasks", json={"title": "fix nav"})
    tid = r.json()["id"]
    client.post(f"/tasks/{tid}/labels", json={"name": "bug"})
    r = client.post(f"/tasks/{tid}/labels", json={"name": "bug"})
    assert r.status_code == 200
    assert r.json() == ["bug"]


def test_attach_label_unknown_task_returns_404(client):
    r = client.post("/tasks/9999/labels", json={"name": "bug"})
    assert r.status_code == 404
    assert r.json()["code"] == "task.not_found"


def test_detach_unattached_label_returns_404(client):
    r = client.post("/tasks", json={"title": "doc tweak"})
    tid = r.json()["id"]
    r = client.delete(f"/tasks/{tid}/labels/chore")
    assert r.status_code == 404
    assert r.json()["code"] == "label.not_attached"


def test_filter_tasks_by_multiple_labels(client):
    a = client.post("/tasks", json={"title": "a"}).json()["id"]
    b = client.post("/tasks", json={"title": "b"}).json()["id"]
    client.post(f"/tasks/{a}/labels", json={"name": "bug"})
    client.post(f"/tasks/{a}/labels", json={"name": "priority/high"})
    client.post(f"/tasks/{b}/labels", json={"name": "bug"})
    r = client.get("/tasks", params=[("label", "bug"), ("label", "priority/high")])
    assert r.status_code == 200
    ids = [row["id"] for row in r.json()]
    assert a in ids and b not in ids
