"""API tests using FastAPI's TestClient against a temporary SQLite database."""

import os
import tempfile

# Point the app at a throwaway database before importing it.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)

SAMPLE = {
    "company": "Example Technologies",
    "role": "Data Analyst",
    "status": "applied",
    "location": "Remote, India",
    "applied_date": "2026-12-25",
    "notes": "Applied via company careers page",
}


def create_sample(**overrides):
    payload = {**SAMPLE, **overrides}
    response = client.post("/applications", json=payload)
    assert response.status_code == 201
    return response.json()


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "running" in response.json()["message"]


def test_create_and_get_application():
    created = create_sample()
    assert created["company"] == "Example Technologies"
    assert created["status"] == "applied"

    response = client.get(f"/applications/{created['id']}")
    assert response.status_code == 200
    assert response.json()["role"] == "Data Analyst"


def test_list_and_filter_by_status():
    create_sample(company="Filter Test Co", status="interview")
    response = client.get("/applications", params={"status": "interview"})
    assert response.status_code == 200
    assert all(item["status"] == "interview" for item in response.json())
    assert any(item["company"] == "Filter Test Co" for item in response.json())


def test_update_status():
    created = create_sample(company="Update Test Co")
    response = client.patch(f"/applications/{created['id']}", json={"status": "screening"})
    assert response.status_code == 200
    assert response.json()["status"] == "screening"
    assert response.json()["company"] == "Update Test Co"  # unchanged fields stay


def test_summary_counts():
    response = client.get("/applications/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 3
    assert set(body["by_status"]) == {"applied", "screening", "interview", "offer", "rejected", "withdrawn"}


def test_delete_application():
    created = create_sample(company="Delete Test Co")
    response = client.delete(f"/applications/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/applications/{created['id']}").status_code == 404


def test_get_missing_application_returns_404():
    assert client.get("/applications/999999").status_code == 404


def test_invalid_status_rejected():
    response = client.post("/applications", json={**SAMPLE, "status": "hired-maybe"})
    assert response.status_code == 422
