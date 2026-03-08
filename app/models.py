"""Pydantic schemas and enumerations for the TaskFlow API."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Status(str, Enum):
    """Task completion status."""

    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class Priority(str, Enum):
    """Task priority level."""

    low = "low"
    medium = "medium"
    high = "high"


class TaskCreate(BaseModel):
    """Schema for creating a new task."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Short, descriptive title for the task.",
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Detailed description of what the task involves.",
    )
    status: Status = Field(
        Status.todo,
        description="Current status of the task.",
    )
    priority: Priority = Field(
        Priority.medium,
        description="Priority level of the task.",
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Optional deadline for the task (ISO 8601 format).",
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Arbitrary labels for categorisation.",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Write unit tests",
                    "description": "Add test coverage for the tasks module.",
                    "priority": "high",
                    "tags": ["testing", "backend"],
                }
            ]
        }
    }


class TaskUpdate(BaseModel):
    """Schema for fully updating an existing task.

    All fields are optional so the client can send a partial payload
    through the PUT endpoint. Fields that are ``None`` will not be
    changed on the persisted record.
    """

    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Updated title.",
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Updated description.",
    )
    status: Optional[Status] = Field(
        None,
        description="Updated status.",
    )
    priority: Optional[Priority] = Field(
        None,
        description="Updated priority.",
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Updated due date.",
    )
    tags: Optional[list[str]] = Field(
        None,
        description="Updated tag list (replaces existing tags).",
    )


class StatusUpdate(BaseModel):
    """Schema for the PATCH status-only endpoint."""

    status: Status = Field(
        ...,
        description="The new status value.",
    )


class Task(BaseModel):
    """Full task representation returned by the API."""

    id: int = Field(..., description="Unique task identifier.")
    title: str
    description: Optional[str] = None
    status: Status
    priority: Priority
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime] = None
    tags: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}
