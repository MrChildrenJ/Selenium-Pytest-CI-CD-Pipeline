import pytest
from fastapi.testclient import TestClient
from todo_api.main import app, _todos


@pytest.fixture(scope="session")
def api_client():
    """FastAPI TestClient — no real network needed."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_todos():
    """Reset in-memory store before each test for full isolation."""
    _todos.clear()
    yield
    _todos.clear()
