from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def scenario_payload() -> dict:
    return {"name": "Isolation study", "description": "Compare an isolated dependency.", "network": {"nodes": [{"id": "source", "name": "Source", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5}, {"id": "dependent", "name": "Dependent", "category": "Healthcare", "criticality": 8, "vulnerability_threshold": 0.5}], "edges": [{"source": "source", "target": "dependent", "dependency_strength": 1.0}]}, "initial_failure_node_ids": ["source"], "interventions": [{"id": "isolate-1", "name": "Segment dependent", "intervention_type": "dependency_isolation", "source_node_id": "source", "dependency_target_id": "dependent", "description": "Remove the dependency in the intervention snapshot."}]}


def test_scenario_baseline_intervention_and_comparison() -> None:
    created = client.post("/api/v1/scenarios", json=scenario_payload())
    assert created.status_code == 201
    scenario_id = created.json()["scenario_id"]
    baseline = client.post(f"/api/v1/scenarios/{scenario_id}/run", json={"variant": "baseline"})
    intervention = client.post(f"/api/v1/scenarios/{scenario_id}/run", json={"variant": "intervention"})
    assert baseline.status_code == 201
    assert intervention.status_code == 201
    comparison = client.post("/api/v1/scenarios/compare", json={"baseline_execution_id": baseline.json()["execution_id"], "intervention_execution_id": intervention.json()["execution_id"]})
    assert comparison.status_code == 200
    assert comparison.json()["improved"] is True
    assert comparison.json()["metrics"]["failed_nodes"]["intervention"] < comparison.json()["metrics"]["failed_nodes"]["baseline"]


def test_invalid_intervention_target_is_rejected() -> None:
    payload = scenario_payload()
    payload["interventions"][0]["dependency_target_id"] = "missing"
    response = client.post("/api/v1/scenarios", json=payload)
    assert response.status_code == 422


def test_scenario_history_and_duplicate() -> None:
    created = client.post("/api/v1/scenarios", json=scenario_payload())
    scenario_id = created.json()["scenario_id"]
    duplicate = client.post(f"/api/v1/scenarios/{scenario_id}/duplicate", json={})
    assert duplicate.status_code == 201
    history = client.get("/api/v1/scenarios")
    assert history.status_code == 200
    assert len(history.json()["scenarios"]) >= 2
    assert client.delete(f"/api/v1/scenarios/{scenario_id}").status_code == 204
