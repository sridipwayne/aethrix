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


def test_example_network_endpoint() -> None:
    response = client.get("/api/v1/simulations/example-network")
    assert response.status_code == 200
    assert len(response.json()["nodes"]) >= 6
    assert {node["category"] for node in response.json()["nodes"]} >= {"Power", "Healthcare", "Emergency Services"}


def test_network_validation_reports_self_dependency() -> None:
    response = client.post("/api/v1/networks/validate", json={"nodes": [{"id": "a", "name": "A", "category": "Other", "criticality": 1, "vulnerability_threshold": 0.5}], "edges": [{"source": "a", "target": "a", "dependency_strength": 1.0}]})
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "Self-dependency" in response.json()["errors"][0]


def test_simulation_endpoint_returns_real_timeline() -> None:
    response = client.post("/api/v1/simulations/run", json={"nodes": [{"id": "power", "name": "Power", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5}, {"id": "hospital", "name": "Hospital", "category": "Healthcare", "criticality": 8, "vulnerability_threshold": 0.5}], "edges": [{"source": "power", "target": "hospital", "dependency_strength": 1.0}], "initial_failure_node_ids": ["power"]})
    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "completed"
    assert [event["node_id"] for event in body["events"]] == ["power", "hospital"]
    assert body["impact"]["failed_nodes"] == 2


def test_simulation_rejects_missing_initial_failure() -> None:
    response = client.post("/api/v1/simulations/run", json={"nodes": [], "edges": [], "initial_failure_node_ids": ["missing"]})
    assert response.status_code == 422
