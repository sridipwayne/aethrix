import pytest

from backend.app.engine.graph_builder import GraphValidationError, build_graph
from backend.app.schemas.network import NetworkDefinition


def node(node_id: str) -> dict:
    return {"id": node_id, "name": node_id, "category": "Other", "criticality": 5, "vulnerability_threshold": 0.5}


def test_valid_directed_graph_construction() -> None:
    graph = build_graph(NetworkDefinition(nodes=[node("a"), node("b")], edges=[{"source": "a", "target": "b", "dependency_strength": 0.75}]))
    assert list(graph.successors("a")) == ["b"]
    assert graph.edges["a", "b"]["dependency_strength"] == 0.75


def test_duplicate_node_ids_are_rejected() -> None:
    with pytest.raises(GraphValidationError, match="Duplicate node IDs"):
        build_graph(NetworkDefinition(nodes=[node("a"), node("a")]))


def test_invalid_edge_reference_is_rejected() -> None:
    with pytest.raises(GraphValidationError, match="target does not exist"):
        build_graph(NetworkDefinition(nodes=[node("a")], edges=[{"source": "a", "target": "missing", "dependency_strength": 1.0}]))


def test_self_dependency_is_rejected() -> None:
    with pytest.raises(GraphValidationError, match="Self-dependency"):
        build_graph(NetworkDefinition(nodes=[node("a")], edges=[{"source": "a", "target": "a", "dependency_strength": 1.0}]))


def test_invalid_dependency_strength_is_rejected_by_schema() -> None:
    with pytest.raises(ValueError):
        NetworkDefinition(nodes=[node("a"), node("b")], edges=[{"source": "a", "target": "b", "dependency_strength": 0}])
