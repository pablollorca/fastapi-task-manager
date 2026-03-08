"""CRUD endpoints for task management.

All routes are mounted under the ``/tasks`` prefix by the main
application module.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import TaskDB, get_db
from app.models import (
    Priority,
    Status,
    StatusUpdate,
    Task,
    TaskCreate,
    TaskUpdate,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _row_to_schema(row: TaskDB) -> Task:
    """Convert a SQLAlchemy row into a Pydantic response model."""
    return Task(
        id=row.id,
        title=row.title,
        description=row.description,
        status=row.status,
        priority=row.priority,
        created_at=row.created_at,
        updated_at=row.updated_at,
        due_date=row.due_date,
        tags=row.tags,
    )


@router.get(
    "",
    response_model=list[Task],
    summary="List tasks",
    description="Retrieve all tasks with optional filtering by status, priority, or search term.",
)
def list_tasks(
    status: Optional[Status] = Query(None, description="Filter by task status."),
    priority: Optional[Priority] = Query(None, description="Filter by priority."),
    search: Optional[str] = Query(
        None,
        max_length=200,
        description="Case-insensitive search across title and description.",
    ),
    skip: int = Query(0, ge=0, description="Number of records to skip."),
    limit: int = Query(100, ge=1, le=500, description="Maximum records to return."),
    db: Session = Depends(get_db),
) -> list[Task]:
    """Return a filtered, paginated list of tasks."""
    query = db.query(TaskDB)

    if status is not None:
        query = query.filter(TaskDB.status == status.value)
    if priority is not None:
        query = query.filter(TaskDB.priority == priority.value)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                TaskDB.title.ilike(pattern),
                TaskDB.description.ilike(pattern),
            )
        )

    rows = query.order_by(TaskDB.created_at.desc()).offset(skip).limit(limit).all()
    return [_row_to_schema(row) for row in rows]


@router.get(
    "/{task_id}",
    response_model=Task,
    summary="Get task",
    description="Retrieve a single task by its unique ID.",
)
def get_task(task_id: int, db: Session = Depends(get_db)) -> Task:
    """Return a single task or raise 404."""
    row = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )
    return _row_to_schema(row)


@router.post(
    "",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    summary="Create task",
    description="Create a new task. Only ``title`` is required.",
)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> Task:
    """Persist a new task and return its full representation."""
    now = datetime.now(timezone.utc)
    row = TaskDB(
        title=payload.title,
        description=payload.description,
        status=payload.status.value,
        priority=payload.priority.value,
        created_at=now,
        updated_at=now,
        due_date=payload.due_date,
    )
    row.tags = payload.tags
    db.add(row)
    db.commit()
    db.refresh(row)
    return _row_to_schema(row)


@router.put(
    "/{task_id}",
    response_model=Task,
    summary="Update task",
    description="Update one or more fields of an existing task.",
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
) -> Task:
    """Apply partial updates to an existing task."""
    row = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "tags":
            row.tags = value
        elif field in ("status", "priority"):
            setattr(row, field, value.value if value is not None else None)
        else:
            setattr(row, field, value)

    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return _row_to_schema(row)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Permanently delete a task by ID.",
)
def delete_task(task_id: int, db: Session = Depends(get_db)) -> None:
    """Remove a task from the database."""
    row = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )
    db.delete(row)
    db.commit()


@router.patch(
    "/{task_id}/status",
    response_model=Task,
    summary="Update task status",
    description="Change only the status of a task without touching other fields.",
)
def update_task_status(
    task_id: int,
    payload: StatusUpdate,
    db: Session = Depends(get_db),
) -> Task:
    """Set the status field and refresh ``updated_at``."""
    row = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )

    row.status = payload.status.value
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return _row_to_schema(row)
