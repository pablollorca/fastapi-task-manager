"""SQLAlchemy database configuration and ORM model for tasks.

Uses SQLite for zero-configuration persistence.  The database file is
created automatically on first run.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Generator

from sqlalchemy import Column, DateTime, Enum, Integer, String, Text, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./taskflow.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class TaskDB(Base):
    """SQLAlchemy ORM model that maps to the ``tasks`` table."""

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(
        Enum("todo", "in_progress", "done", name="task_status"),
        nullable=False,
        default="todo",
    )
    priority = Column(
        Enum("low", "medium", "high", name="task_priority"),
        nullable=False,
        default="medium",
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    due_date = Column(DateTime, nullable=True)
    tags_json = Column(Text, nullable=False, default="[]")

    @property
    def tags(self) -> list[str]:
        """Deserialise the JSON-encoded tag list."""
        return json.loads(self.tags_json) if self.tags_json else []

    @tags.setter
    def tags(self, value: list[str]) -> None:
        """Serialise a Python list into JSON for storage."""
        self.tags_json = json.dumps(value)


def create_tables() -> None:
    """Create all tables defined by the ORM metadata."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session.

    The session is automatically closed when the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
