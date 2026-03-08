"""FastAPI application entry point for the TaskFlow API."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_tables
from app.routes.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler.

    Creates database tables on startup.
    """
    create_tables()
    yield


app = FastAPI(
    title="TaskFlow API",
    description="A RESTful task management API built with FastAPI.",
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(tasks_router)


# ---------------------------------------------------------------------------
# Root endpoint
# ---------------------------------------------------------------------------
@app.get("/", tags=["info"], summary="API information")
def root() -> dict:
    """Return basic API metadata and a health-check indicator."""
    return {
        "name": "TaskFlow API",
        "version": "1.0.0",
        "description": "RESTful Task Management API",
        "docs": "/docs",
        "health": "ok",
    }
