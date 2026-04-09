import os
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient


def create_client():
    temp_dir = tempfile.TemporaryDirectory()
    db_path = Path(temp_dir.name) / "test_incidents.db"
    os.environ["DB_PATH"] = str(db_path)

    from app.main import app

    client = TestClient(app)
    return client, temp_dir


def test_create_and_get_incident():
    client, temp_dir = create_client()
    try:
        response = client.post(
            "/incidents",
            json={
                "title": "Database connection spike",
                "description": "Service started timing out",
                "severity": "high",
            },
        )
        assert response.status_code == 201
        incident = response.json()
        assert incident["status"] == "open"

        get_response = client.get(f"/incidents/{incident['id']}")
        assert get_response.status_code == 200
        assert get_response.json()["title"] == "Database connection spike"
    finally:
        temp_dir.cleanup()



def test_mttr_after_resolution():
    client, temp_dir = create_client()
    try:
        created = client.post(
            "/incidents",
            json={
                "title": "API health failure",
                "description": "Intermittent 500s",
                "severity": "critical",
            },
        )
        incident_id = created.json()["id"]

        resolved = client.patch(f"/incidents/{incident_id}/resolve")
        assert resolved.status_code == 200

        mttr = client.get("/metrics/mttr")
        assert mttr.status_code == 200
        payload = mttr.json()
        assert payload["resolved_incident_count"] >= 1
        assert payload["mttr_seconds"] >= 0
    finally:
        temp_dir.cleanup()



def test_validation_on_bad_payload():
    client, temp_dir = create_client()
    try:
        response = client.post(
            "/incidents",
            json={
                "title": "x",
                "description": "bad payload",
                "severity": "urgent",
            },
        )
        assert response.status_code == 422
    finally:
        temp_dir.cleanup()
