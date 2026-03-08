"""Test suite for the TaskFlow API task endpoints.

Uses an in-memory SQLite database so tests are isolated and fast.
"""

from typing import List, Optional

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

# ---------------------------------------------------------------------------
# Test database setup
# ---------------------------------------------------------------------------
SQLALCHEMY_TEST_URL = "sqlite:///./test_taskflow.db"

test_engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Yield a session bound to the test database."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop them afterwards."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _create_task(
    title: str = "Test task",
    description: str = "A test task",
    priority: str = "medium",
    status: str = "todo",
    tags: Optional[List[str]] = None,
) -> dict:
    """Create a task via the API and return the response JSON."""
    payload: dict = {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
    }
    if tags is not None:
        payload["tags"] = tags
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    return response.json()


# ---------------------------------------------------------------------------
# Root endpoint
# ---------------------------------------------------------------------------
class TestRootEndpoint:
    """Tests for the ``GET /`` health-check endpoint."""

    def test_root_returns_api_info(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "TaskFlow API"
        assert data["health"] == "ok"


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------
class TestCreateTask:
    """Tests for ``POST /tasks``."""

    def test_create_task_minimal(self):
        response = client.post("/tasks", json={"title": "Minimal task"})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal task"
        assert data["status"] == "todo"
        assert data["priority"] == "medium"
        assert data["id"] is not None

    def test_create_task_full(self):
        task = _create_task(
            title="Full task",
            description="Detailed description",
            priority="high",
            tags=["backend", "urgent"],
        )
        assert task["title"] == "Full task"
        assert task["priority"] == "high"
        assert task["tags"] == ["backend", "urgent"]
        assert task["created_at"] is not None
        assert task["updated_at"] is not None

    def test_create_task_empty_title_rejected(self):
        response = client.post("/tasks", json={"title": ""})
        assert response.status_code == 422

    def test_create_task_missing_title_rejected(self):
        response = client.post("/tasks", json={"description": "No title"})
        assert response.status_code == 422

    def test_create_task_invalid_priority_rejected(self):
        response = client.post(
            "/tasks", json={"title": "Bad priority", "priority": "critical"}
        )
        assert response.status_code == 422


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------
class TestGetTasks:
    """Tests for ``GET /tasks`` and ``GET /tasks/{id}``."""

    def test_list_tasks_empty(self):
        response = client.get("/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_tasks_returns_created(self):
        _create_task(title="Task A")
        _create_task(title="Task B")
        response = client.get("/tasks")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_task_by_id(self):
        created = _create_task(title="Specific task")
        response = client.get(f"/tasks/{created['id']}")
        assert response.status_code == 200
        assert response.json()["title"] == "Specific task"

    def test_get_task_not_found(self):
        response = client.get("/tasks/99999")
        assert response.status_code == 404


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------
class TestFiltering:
    """Tests for query-parameter filtering on ``GET /tasks``."""

    def test_filter_by_status(self):
        _create_task(title="Todo task", status="todo")
        _create_task(title="Done task", status="done")

        response = client.get("/tasks?status=done")
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Done task"

    def test_filter_by_priority(self):
        _create_task(title="Low task", priority="low")
        _create_task(title="High task", priority="high")

        response = client.get("/tasks?priority=high")
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "High task"

    def test_search_in_title(self):
        _create_task(title="Deploy to production")
        _create_task(title="Write documentation")

        response = client.get("/tasks?search=deploy")
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Deploy to production"

    def test_search_in_description(self):
        _create_task(title="Generic", description="Fix the authentication bug")
        _create_task(title="Other", description="Unrelated work")

        response = client.get("/tasks?search=authentication")
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Generic"

    def test_pagination(self):
        for i in range(5):
            _create_task(title=f"Task {i}")

        response = client.get("/tasks?skip=2&limit=2")
        data = response.json()
        assert len(data) == 2


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------
class TestUpdateTask:
    """Tests for ``PUT /tasks/{id}``."""

    def test_update_title(self):
        created = _create_task(title="Old title")
        response = client.put(
            f"/tasks/{created['id']}",
            json={"title": "New title"},
        )
        assert response.status_code == 200
        assert response.json()["title"] == "New title"

    def test_update_multiple_fields(self):
        created = _create_task()
        response = client.put(
            f"/tasks/{created['id']}",
            json={"priority": "high", "status": "in_progress"},
        )
        data = response.json()
        assert data["priority"] == "high"
        assert data["status"] == "in_progress"

    def test_update_nonexistent_task(self):
        response = client.put("/tasks/99999", json={"title": "Nope"})
        assert response.status_code == 404


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------
class TestDeleteTask:
    """Tests for ``DELETE /tasks/{id}``."""

    def test_delete_task(self):
        created = _create_task()
        response = client.delete(f"/tasks/{created['id']}")
        assert response.status_code == 204

        # Confirm it is gone
        response = client.get(f"/tasks/{created['id']}")
        assert response.status_code == 404

    def test_delete_nonexistent_task(self):
        response = client.delete("/tasks/99999")
        assert response.status_code == 404


# ---------------------------------------------------------------------------
# Patch status
# ---------------------------------------------------------------------------
class TestPatchStatus:
    """Tests for ``PATCH /tasks/{id}/status``."""

    def test_patch_status(self):
        created = _create_task()
        response = client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "done"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "done"

    def test_patch_status_invalid(self):
        created = _create_task()
        response = client.patch(
            f"/tasks/{created['id']}/status",
            json={"status": "cancelled"},
        )
        assert response.status_code == 422

    def test_patch_status_nonexistent(self):
        response = client.patch(
            "/tasks/99999/status",
            json={"status": "done"},
        )
        assert response.status_code == 404
