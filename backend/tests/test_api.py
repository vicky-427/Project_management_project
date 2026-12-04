import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

SQLALCHEMY_TEST_URL = "sqlite:///./test_appzeon.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def register_user(name, email, password, role):
    res = client.post("/api/auth/register", json={
        "full_name": name, "email": email, "password": password, "role": role
    })
    assert res.status_code == 201
    return res.json()


def test_1_auth_register_and_login():
    reg = register_user("Admin User", "admin@appzeon.com", "secret123", "Admin")
    assert "access_token" in reg
    login = client.post("/api/auth/login", json={"email": "admin@appzeon.com", "password": "secret123"})
    assert login.status_code == 200
    assert login.json()["user"]["role"] == "Admin"


def test_2_rbac_prevent_developer_creating_project():
    dev = register_user("Dev One", "dev1@appzeon.com", "secret123", "Developer")
    headers = {"Authorization": f"Bearer {dev['access_token']}"}
    res = client.post("/api/projects", headers=headers, json={
        "name": "Unauthorized Project",
        "start_date": "2026-12-01",
        "end_date": "2026-12-30",
    })
    assert res.status_code == 403


def test_3_project_crud_and_pm_assignment():
    admin = register_user("Admin", "admin@appzeon.com", "secret123", "Admin")
    pm = register_user("PM One", "pm@appzeon.com", "secret123", "Project Manager")
    dev = register_user("Dev One", "dev@appzeon.com", "secret123", "Developer")

    admin_headers = {"Authorization": f"Bearer {admin['access_token']}"}
    create_res = client.post("/api/projects", headers=admin_headers, json={
        "name": "Core Platform",
        "description": "Main release",
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "manager_id": pm["user"]["id"],
        "developer_ids": [dev["user"]["id"]],
    })
    assert create_res.status_code == 201
    pid = create_res.json()["id"]

    pm_headers = {"Authorization": f"Bearer {pm['access_token']}"}
    get_res = client.get(f"/api/projects/{pid}", headers=pm_headers)
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Core Platform"


def test_4_task_crud_and_unauthorized_developer_isolation():
    admin = register_user("Admin", "admin@appzeon.com", "secret123", "Admin")
    pm = register_user("PM", "pm@appzeon.com", "secret123", "Project Manager")
    dev1 = register_user("Dev1", "dev1@appzeon.com", "secret123", "Developer")
    dev2 = register_user("Dev2", "dev2@appzeon.com", "secret123", "Developer")

    proj = client.post("/api/projects", headers={"Authorization": f"Bearer {admin['access_token']}"}, json={
        "name": "Alpha",
        "start_date": "2026-12-01",
        "end_date": "2026-12-31",
        "manager_id": pm["user"]["id"],
        "developer_ids": [dev1["user"]["id"], dev2["user"]["id"]],
    }).json()

    task = client.post("/api/tasks", headers={"Authorization": f"Bearer {pm['access_token']}"}, json={
        "title": "Implement JWT",
        "project_id": proj["id"],
        "assigned_to": dev1["user"]["id"],
        "priority": "High",
        "start_date": "2026-12-02",
        "due_date": "2026-12-10",
    }).json()

    # Dev2 tries to read/modify Dev1's task by ID
    forbidden = client.get(f"/api/tasks/{task['id']}", headers={"Authorization": f"Bearer {dev2['access_token']}"})
    assert forbidden.status_code == 403

    # Dev1 updates status to In Review
    ok = client.patch(
        f"/api/tasks/{task['id']}",
        headers={"Authorization": f"Bearer {dev1['access_token']}"},
        json={"status": "In Review"},
    )
    assert ok.status_code == 200
    assert ok.json()["status"] == "In Review"


def test_5_invalid_input_validation():
    admin = register_user("Admin", "admin@appzeon.com", "secret123", "Admin")
    res = client.post("/api/projects", headers={"Authorization": f"Bearer {admin['access_token']}"}, json={
        "name": "Invalid Dates Project",
        "start_date": "2026-12-20",
        "end_date": "2026-12-01",
    })
    assert res.status_code == 422
