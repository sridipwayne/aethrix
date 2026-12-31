from collections import deque

import networkx as nx

from backend.app.schemas.network import NodeStatus
from backend.app.schemas.simulation import ImpactAnalytics


def propagation_depth(graph: nx.DiGraph, initial_failures: list[str], impacted_nodes: set[str]) -> int:
    distances: dict[str, int] = {node_id: 0 for node_id in initial_failures}
    queue = deque(initial_failures)
    while queue:
        current = queue.popleft()
        for dependent in sorted(graph.successors(current)):
            if dependent not in distances:
                distances[dependent] = distances[current] + 1
                queue.append(dependent)
    return max((distances[node_id] for node_id in impacted_nodes if node_id in distances), default=0)


def calculate_impact(graph: nx.DiGraph, initial_failures: list[str]) -> ImpactAnalytics:
    total_nodes = graph.number_of_nodes()
    counts = {status: 0 for status in NodeStatus}
    weighted_impact = 0.0
    total_criticality = 0.0
    impacted: set[str] = set()
    for node_id, data in graph.nodes(data=True):
        status = NodeStatus(data.get("status", NodeStatus.HEALTHY))
        counts[status] += 1
        criticality = float(data["criticality"])
        total_criticality += criticality
        factor = 0.5 if status == NodeStatus.DEGRADED else 1.0 if status == NodeStatus.FAILED else 0.0
        weighted_impact += criticality * factor
        if status in {NodeStatus.DEGRADED, NodeStatus.FAILED}:
            impacted.add(node_id)
    impacted_nodes = len(impacted)
    resilience_score = 100.0 if total_criticality == 0 else max(0.0, min(100.0, 100.0 * (1 - weighted_impact / total_criticality)))
    return ImpactAnalytics(total_nodes=total_nodes, healthy_nodes=counts[NodeStatus.HEALTHY], degraded_nodes=counts[NodeStatus.DEGRADED], failed_nodes=counts[NodeStatus.FAILED], impacted_nodes=impacted_nodes, impacted_percentage=0.0 if total_nodes == 0 else impacted_nodes / total_nodes * 100, maximum_propagation_depth=propagation_depth(graph, initial_failures, impacted), initial_failure_count=len(initial_failures), criticality_weighted_impact=weighted_impact, resilience_score=resilience_score)
