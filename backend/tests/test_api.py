from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_dashboard_summary_endpoint() -> None:
    response = client.get("/api/v1/dashboard/summary")
    body = response.json()
    assert response.status_code == 200
    assert body["data_source"] == "demonstration"
    assert body["total_nodes"] == body["healthy_nodes"] + body["degraded_nodes"] + body["failed_nodes"]


def test_dashboard_activity_endpoint() -> None:
    response = client.get("/api/v1/dashboard/activity")
    assert response.status_code == 200
    assert len(response.json()["events"]) == 3
