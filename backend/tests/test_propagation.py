from backend.app.engine.graph_builder import build_graph
from backend.app.engine.propagation import propagate_failures
from backend.app.schemas.network import NodeStatus


def test_single_failure_cascades_in_rounds_and_preserves_isolated_node(chain_network) -> None:
    result = propagate_failures(build_graph(chain_network), ["power"])
    statuses = {node_id: data["status"] for node_id, data in result.graph.nodes(data=True)}
    assert statuses == {"power": NodeStatus.FAILED, "hospital": NodeStatus.FAILED, "dispatch": NodeStatus.FAILED, "isolated": NodeStatus.HEALTHY}
    assert [(event.node_id, event.round_number) for event in result.events] == [("power", 0), ("hospital", 1), ("dispatch", 2)]


def test_partial_dependency_loss_degrades_below_threshold(chain_network) -> None:
    from backend.app.schemas.network import NetworkDefinition

    network = NetworkDefinition(nodes=[*chain_network.nodes, {"id": "backup", "name": "Backup", "category": "Power", "criticality": 5, "vulnerability_threshold": 0.5}], edges=[{"source": "power", "target": "hospital", "dependency_strength": 0.4}, {"source": "backup", "target": "hospital", "dependency_strength": 0.6}])
    result = propagate_failures(build_graph(network), ["power"])
    hospital_event = next(event for event in result.events if event.node_id == "hospital")
    assert hospital_event.new_status == NodeStatus.DEGRADED
    assert hospital_event.failed_dependency_ratio == 0.4


def test_multiple_initial_failures_are_sorted_and_deterministic(chain_network) -> None:
    graph = build_graph(chain_network)
    first = propagate_failures(graph, ["hospital", "power"])
    second = propagate_failures(graph, ["power", "hospital"])
    assert first.events == second.events
    assert first.initial_failures == ["hospital", "power"]


def test_cycle_terminates_without_duplicate_state_changes() -> None:
    from backend.app.schemas.network import NetworkDefinition

    network = NetworkDefinition(nodes=[{"id": "a", "name": "A", "category": "Other", "criticality": 1, "vulnerability_threshold": 0.5}, {"id": "b", "name": "B", "category": "Other", "criticality": 1, "vulnerability_threshold": 0.5}], edges=[{"source": "a", "target": "b", "dependency_strength": 1.0}, {"source": "b", "target": "a", "dependency_strength": 1.0}])
    result = propagate_failures(build_graph(network), ["a"])
    assert [event.node_id for event in result.events] == ["a", "b"]


def test_no_initial_failures_produces_no_events(chain_network) -> None:
    result = propagate_failures(build_graph(chain_network), [])
    assert result.events == []
