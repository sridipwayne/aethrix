from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def component(node_id: str) -> dict:
    return {"id": node_id, "name": f"{node_id} component", "category": "Other", "criticality": 5, "vulnerability_threshold": 0.5, "status": "healthy", "metadata": {}}


def test_retrieve_demo_network_has_realistic_scale() -> None:
    response = client.get("/api/v1/network")
    assert response.status_code == 200
    assert len(response.json()["nodes"]) == 16
    assert len(response.json()["edges"]) == 19


def test_create_update_and_delete_node() -> None:
    node_id = "day3-test-node"
    created = client.post("/api/v1/network/nodes", json=component(node_id))
    assert created.status_code == 201
    updated = client.put(f"/api/v1/network/nodes/{node_id}", json={"name": "Updated component", "criticality": 8})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated component"
    deleted = client.delete(f"/api/v1/network/nodes/{node_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/network/nodes/{node_id}").status_code == 404


def test_duplicate_node_is_rejected() -> None:
    node_id = "day3-duplicate-node"
    assert client.post("/api/v1/network/nodes", json=component(node_id)).status_code == 201
    duplicate = client.post("/api/v1/network/nodes", json=component(node_id))
    assert duplicate.status_code == 409
    client.delete(f"/api/v1/network/nodes/{node_id}")


def test_create_and_delete_dependency() -> None:
    edge = {"source": "power-generation", "target": "fuel-depot", "dependency_strength": 0.3, "dependency_type": "test"}
    created = client.post("/api/v1/network/edges", json=edge)
    assert created.status_code == 201
    duplicate = client.post("/api/v1/network/edges", json=edge)
    assert duplicate.status_code == 422
    deleted = client.delete("/api/v1/network/edges/power-generation/fuel-depot")
    assert deleted.status_code == 204


def test_invalid_dependency_is_rejected() -> None:
    response = client.post("/api/v1/network/edges", json={"source": "power-generation", "target": "missing-node", "dependency_strength": 0.5})
    assert response.status_code == 422
