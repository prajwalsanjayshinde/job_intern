from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app import models  # noqa: F401
from app.db import get_session
from app.main import create_app


@pytest.fixture()
def client():
    app = create_app()

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def _get_session_override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = _get_session_override
    with TestClient(app) as c:
        yield c


def test_health(client: TestClient):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_applications_crud_and_analytics(client: TestClient):
    payload = {"company": "Acme", "role": "SWE Intern", "status": "applied"}
    r = client.post("/api/v1/applications", json=payload)
    assert r.status_code == 201
    app_id = r.json()["id"]

    r = client.get("/api/v1/applications")
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.patch(f"/api/v1/applications/{app_id}", json={"status": "interview"})
    assert r.status_code == 200
    assert r.json()["status"] == "interview"

    r = client.get("/api/v1/analytics/summary")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["by_status"]["interview"] == 1

    r = client.delete(f"/api/v1/applications/{app_id}")
    assert r.status_code == 204


def test_reminders_crud(client: TestClient):
    r = client.post("/api/v1/applications", json={"company": "Beta", "role": "Data Intern"})
    app_id = r.json()["id"]

    remind_at = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    r = client.post("/api/v1/reminders", json={"application_id": app_id, "remind_at": remind_at, "message": "Follow up"})
    assert r.status_code == 201
    rem_id = r.json()["id"]

    r = client.get("/api/v1/reminders", params={"application_id": app_id})
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.patch(f"/api/v1/reminders/{rem_id}", json={"done": True})
    assert r.status_code == 200
    assert r.json()["done"] is True

    r = client.delete(f"/api/v1/reminders/{rem_id}")
    assert r.status_code == 204

