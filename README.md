# TaskFlow API - RESTful Task Management

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A clean, fully functional RESTful API for task management built with **FastAPI**, **SQLAlchemy**, and **Pydantic**. Designed as a demonstration of modern Python backend development practices including type safety, input validation, comprehensive error handling, and automated testing.

---

## Features

- Full CRUD operations for task management
- Filtering by status, priority, and free-text search
- Automatic input validation via Pydantic schemas
- SQLite persistence with SQLAlchemy ORM
- Interactive API documentation (Swagger UI & ReDoc)
- CORS middleware for frontend integration
- Comprehensive test suite with pytest
- Docker support for containerized deployment

## Tech Stack

| Layer         | Technology             |
|---------------|------------------------|
| Framework     | FastAPI                |
| ORM           | SQLAlchemy 2.0         |
| Validation    | Pydantic v2            |
| Database      | SQLite                 |
| Testing       | pytest + HTTPX         |
| Server        | Uvicorn                |

## API Endpoints

| Method   | Path                      | Description                        |
|----------|---------------------------|------------------------------------|
| `GET`    | `/`                       | API information and health check   |
| `GET`    | `/tasks`                  | List tasks (with optional filters) |
| `GET`    | `/tasks/{task_id}`        | Get a single task by ID            |
| `POST`   | `/tasks`                  | Create a new task                  |
| `PUT`    | `/tasks/{task_id}`        | Fully update an existing task      |
| `DELETE` | `/tasks/{task_id}`        | Delete a task                      |
| `PATCH`  | `/tasks/{task_id}/status` | Update only the task status        |

### Query Parameters for `GET /tasks`

| Parameter  | Type   | Description                          |
|------------|--------|--------------------------------------|
| `status`   | string | Filter by status: `todo`, `in_progress`, `done` |
| `priority` | string | Filter by priority: `low`, `medium`, `high`     |
| `search`   | string | Search in title and description      |
| `skip`     | int    | Number of records to skip (default: 0)           |
| `limit`    | int    | Max records to return (default: 100)             |

## Installation

### Prerequisites

- Python 3.10 or higher
- pip

### Local Setup

```bash
# Clone the repository
git clone https://github.com/your-username/fastapi-task-manager.git
cd fastapi-task-manager

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### Docker

```bash
# Build the image
docker build -t taskflow-api .

# Run the container
docker run -p 8000:8000 taskflow-api
```

## Usage

### Interactive Documentation

Once the server is running, visit:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### Example Requests

**Create a task:**

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Write unit tests",
    "description": "Add coverage for the tasks module",
    "priority": "high",
    "tags": ["testing", "backend"]
  }'
```

**List tasks filtered by status:**

```bash
curl "http://127.0.0.1:8000/tasks?status=todo&priority=high"
```

**Update task status:**

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

## Running Tests

```bash
pytest tests/ -v
```

## Project Structure

```
fastapi-task-manager/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application entry point
│   ├── models.py        # Pydantic schemas and enums
│   ├── database.py      # SQLAlchemy models and session management
│   └── routes/
│       ├── __init__.py
│       └── tasks.py     # Task CRUD endpoints
├── tests/
│   └── test_tasks.py    # API test suite
├── requirements.txt
├── Dockerfile
├── LICENSE
├── .gitignore
└── README.md
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
