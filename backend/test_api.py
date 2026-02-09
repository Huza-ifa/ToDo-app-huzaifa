
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from main import app
from db import get_session
from models import User, Task
from security import get_password_hash
from unittest.mock import MagicMock, patch

# Setup in-memory SQLite database for testing
sqlite_file_name = "database.db"
sqlite_url = "sqlite://"  # In-memory

engine = create_engine(
    sqlite_url, 
    connect_args={"check_same_thread": False}, 
    poolclass=StaticPool
)

def get_session_override():
    with Session(engine) as session:
        yield session

app.dependency_overrides[get_session] = get_session_override

client = TestClient(app)

@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

@pytest.fixture(autouse=True)
def run_around_tests():
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Todo AI API"}

def test_register_user():
    response = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "name": "Test User"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_login_user():
    # Register first
    client.post(
        "/api/auth/register",
        json={"email": "login@example.com", "password": "password123", "name": "Login User"}
    )
    
    # Login
    response = client.post(
        "/api/auth/login",
        data={"username": "login@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    return data["access_token"]

def test_create_task():
    token = test_login_user()
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post(
        "/api/tasks/",
        json={"title": "Test Task", "description": "Do this"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Do this"
    assert data["completed"] is False

def test_list_tasks():
    token = test_login_user()
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create two tasks
    client.post("/api/tasks/", json={"title": "Task 1"}, headers=headers)
    client.post("/api/tasks/", json={"title": "Task 2"}, headers=headers)
    
    response = client.get("/api/tasks/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

def test_toggle_task():
    token = test_login_user()
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create task
    create_res = client.post("/api/tasks/", json={"title": "Task 1"}, headers=headers)
    task_id = create_res.json()["id"]
    
    # Toggle
    response = client.patch(f"/api/tasks/{task_id}/toggle", headers=headers)
    assert response.status_code == 200
    assert response.json()["completed"] is True
    
    # Toggle back
    response = client.patch(f"/api/tasks/{task_id}/toggle", headers=headers)
    assert response.status_code == 200
    assert response.json()["completed"] is False

@patch("routes.chat.client.chat.completions.create")
def test_chat_endpoint(mock_openai):
    token = test_login_user()
    headers = {"Authorization": f"Bearer {token}"}
    
    # Mock OpenAI response
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "I have added the task."
    mock_response.choices[0].message.tool_calls = None
    mock_openai.return_value = mock_response
    
    response = client.post(
        "/api/chat/",
        json={"message": "Add a task"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "I have added the task."
    assert "conversation_id" in data

