from collections.abc import Iterable

import networkx as nx

from backend.app.schemas.network import NetworkDefinition


class GraphValidationError(ValueError):
    def __init__(self, errors: Iterable[str]):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


def validate_network(network: NetworkDefinition) -> list[str]:
    errors: list[str] = []
    node_ids = [node.id for node in network.nodes]
    duplicate_ids = sorted({node_id for node_id in node_ids if node_ids.count(node_id) > 1})
    if duplicate_ids:
        errors.append(f"Duplicate node IDs: {', '.join(duplicate_ids)}")
    known_ids = set(node_ids)
    edge_pairs = [(edge.source, edge.target) for edge in network.edges]
    duplicate_edges = sorted({pair for pair in edge_pairs if edge_pairs.count(pair) > 1})
    for source, target in duplicate_edges:
        errors.append(f"Duplicate dependency edge: {source} -> {target}")
    for edge in network.edges:
        if edge.source == edge.target:
            errors.append(f"Self-dependency is not allowed: {edge.source}")
        if edge.source not in known_ids:
            errors.append(f"Dependency source does not exist: {edge.source}")
        if edge.target not in known_ids:
            errors.append(f"Dependency target does not exist: {edge.target}")
    return errors


def build_graph(network: NetworkDefinition) -> nx.DiGraph:
    errors = validate_network(network)
    if errors:
        raise GraphValidationError(errors)
    graph = nx.DiGraph()
    for node in network.nodes:
        graph.add_node(node.id, **node.model_dump())
    for edge in network.edges:
        graph.add_edge(edge.source, edge.target, **edge.model_dump())
    return graph
