from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def simulation_request() -> dict:
    return {"nodes": [{"id": "source", "name": "Source", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5},
                       {"id": "dependent", "name": "Dependent", "category": "Healthcare", "criticality": 8, "vulnerability_threshold": 0.5}],
                         "edges": [{"source": "source", "target": "dependent", "dependency_strength": 1.0}], "initial_failure_node_ids": ["source"]}


def test_post_simulation_and_retrieve_history() -> None:
    created = client.post("/api/v1/simulations", json=simulation_request())
    assert created.status_code == 201
    simulation_id = created.json()["simulation_id"]
    assert client.get(f"/api/v1/simulations/{simulation_id}").status_code == 200
    events = client.get(f"/api/v1/simulations/{simulation_id}/events")
    assert events.status_code == 200
    assert [event["node_id"] for event in events.json()] == ["source", "dependent"]
    results = client.get(f"/api/v1/simulations/{simulation_id}/results")
    assert results.status_code == 200
    assert results.json()["simulation_id"] == simulation_id


def test_history_lists_completed_simulation() -> None:
    created = client.post("/api/v1/simulations", json=simulation_request())
    simulation_id = created.json()["simulation_id"]
    history = client.get("/api/v1/simulations")
    assert history.status_code == 200
    assert any(item["simulation_id"] == simulation_id for item in history.json()["simulations"])


def test_simulation_does_not_mutate_network_store() -> None:
    before = client.get("/api/v1/network").json()
    response = client.post("/api/v1/simulations", json={**before, "initial_failure_node_ids": [before["nodes"][0]["id"]]})
    assert response.status_code == 201
    after = client.get("/api/v1/network").json()
    assert after == before
