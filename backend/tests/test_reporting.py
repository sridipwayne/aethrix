from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def request_payload() -> dict:
    return {"nodes": [{"id": "source", "name": "Source", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5}, {"id": "dependent", "name": "Dependent", "category": "Healthcare", "criticality": 8, "vulnerability_threshold": 0.5}], "edges": [{"source": "source", "target": "dependent", "dependency_strength": 1.0}], "initial_failure_node_ids": ["source"]}


def test_simulation_reports_use_stored_results() -> None:
    created = client.post("/api/v1/simulations", json=request_payload())
    assert created.status_code == 201
    simulation_id = created.json()["simulation_id"]
    pdf = client.get(f"/api/v1/simulations/{simulation_id}/report/pdf")
    csv = client.get(f"/api/v1/simulations/{simulation_id}/report/csv")
    analytics = client.get(f"/api/v1/simulations/{simulation_id}/analytics")
    assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf" and pdf.content.startswith(b"%PDF")
    assert csv.status_code == 200 and "text/csv" in csv.headers["content-type"] and b"record_type" in csv.content
    assert analytics.status_code == 200 and analytics.json()["metrics"]["failed_nodes"] == 2


def test_network_analytics_reports_real_graph() -> None:
    response = client.get("/api/v1/analytics/network")
    assert response.status_code == 200
    assert response.json()["total_nodes"] == 16
    assert response.json()["total_edges"] == 19
