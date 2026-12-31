from backend.app.engine.graph_builder import build_graph
from backend.app.engine.metrics import calculate_impact
from backend.app.engine.propagation import propagate_failures
from backend.app.schemas.network import NetworkDefinition


def test_impact_percentage_weighted_impact_and_resilience_score() -> None:
    network = NetworkDefinition(nodes=[
        {"id": "a", "name": "A", "category": "Other", "criticality": 10, "vulnerability_threshold": 0.5},
        {"id": "b", "name": "B", "category": "Other", "criticality": 5, "vulnerability_threshold": 0.5},
        {"id": "c", "name": "C", "category": "Other", "criticality": 5, "vulnerability_threshold": 0.5},
    ], edges=[{"source": "a", "target": "b", "dependency_strength": 1.0}])
    result = propagate_failures(build_graph(network), ["a"])
    impact = calculate_impact(result.graph, result.initial_failures)
    assert impact.impacted_nodes == 2
    assert impact.impacted_percentage == (2 / 3) * 100
    assert impact.criticality_weighted_impact == 15
    assert impact.resilience_score == 25
    assert impact.maximum_propagation_depth == 1


def test_empty_network_has_full_neutral_resilience() -> None:
    impact = calculate_impact(build_graph(NetworkDefinition()), [])
    assert impact.total_nodes == 0
    assert impact.resilience_score == 100
    assert impact.impacted_percentage == 0
