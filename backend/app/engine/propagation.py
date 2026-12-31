from dataclasses import dataclass

import networkx as nx

from backend.app.schemas.network import NodeStatus
from backend.app.schemas.simulation import SimulationEvent


@dataclass(frozen=True)
class PropagationResult:
    graph: nx.DiGraph
    events: list[SimulationEvent]
    initial_failures: list[str]


def propagate_failures(graph: nx.DiGraph, initial_failures: list[str]) -> PropagationResult:
    working_graph = graph.copy()
    normalized_initial = sorted(set(initial_failures))
    missing = sorted(set(normalized_initial) - set(working_graph.nodes))
    if missing:
        raise ValueError(f"Initial failure node IDs do not exist: {', '.join(missing)}")

    events: list[SimulationEvent] = []
    for node_id in normalized_initial:
        node = working_graph.nodes[node_id]
        previous = NodeStatus(node.get("status", NodeStatus.HEALTHY))
        node["status"] = NodeStatus.FAILED
        events.append(SimulationEvent(event_id=f"event-{len(events) + 1:04d}", round_number=0, node_id=node_id, node_name=node["name"], previous_status=previous, new_status=NodeStatus.FAILED, event_type="initial_failure", reason="Initial failure injected by operator.", failed_dependency_ratio=0.0))

    round_number = 1
    while True:
        snapshot = {node_id: NodeStatus(data.get("status", NodeStatus.HEALTHY)) for node_id, data in working_graph.nodes(data=True)}
        failed_snapshot = {node_id for node_id, status in snapshot.items() if status == NodeStatus.FAILED}
        changes: list[tuple[str, NodeStatus, float, str, str]] = []
        for node_id in sorted(working_graph.nodes):
            if snapshot[node_id] == NodeStatus.FAILED:
                continue
            incoming = list(working_graph.in_edges(node_id, data=True))
            total_strength = sum(float(data["dependency_strength"]) for _, _, data in incoming)
            failed_strength = sum(float(data["dependency_strength"]) for source, _, data in incoming if source in failed_snapshot)
            ratio = failed_strength / total_strength if total_strength else 0.0
            threshold = float(working_graph.nodes[node_id]["vulnerability_threshold"])
            if ratio >= threshold and ratio > 0:
                next_status = NodeStatus.FAILED
                reason = f"Failed dependency ratio {ratio:.3f} reached vulnerability threshold {threshold:.3f}."
                event_type = "failure_propagation"
            elif ratio > 0:
                next_status = NodeStatus.DEGRADED
                reason = f"Failed dependency ratio {ratio:.3f} is below vulnerability threshold {threshold:.3f}."
                event_type = "degradation"
            else:
                next_status = snapshot[node_id]
                reason = "No failed upstream dependency was detected."
                event_type = ""
            if next_status != snapshot[node_id]:
                changes.append((node_id, next_status, ratio, reason, event_type))
        if not changes:
            break
        for node_id, next_status, ratio, reason, event_type in changes:
            working_graph.nodes[node_id]["status"] = next_status
            events.append(SimulationEvent(event_id=f"event-{len(events) + 1:04d}", round_number=round_number, node_id=node_id, node_name=working_graph.nodes[node_id]["name"], previous_status=snapshot[node_id], new_status=next_status, event_type=event_type, reason=reason, failed_dependency_ratio=ratio))
        round_number += 1
    return PropagationResult(graph=working_graph, events=events, initial_failures=normalized_initial)
