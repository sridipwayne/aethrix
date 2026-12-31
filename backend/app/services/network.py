from copy import deepcopy
from threading import RLock

from backend.app.engine.graph_builder import GraphValidationError, validate_network
from backend.app.schemas.network import DependencyEdge, InfrastructureNode, InfrastructureNodeUpdate, NetworkDefinition


def _sample_network() -> NetworkDefinition:
    def node(node_id: str, name: str, category: str, criticality: int, threshold: float) -> dict:
        return {"id": node_id, "name": name, "category": category, "criticality": criticality, "vulnerability_threshold": threshold, "metadata": {"sample": True, "source": "AETHRIX demonstration network"}}

    nodes = [
        node("power-generation", "North Power Generation", "Power", 10, 0.5),
        node("power-grid", "Metropolitan Power Grid", "Power", 10, 0.6),
        node("water-treatment", "Central Water Treatment", "Water", 9, 0.6),
        node("water-distribution", "Water Distribution Network", "Water", 8, 0.6),
        node("hospital-central", "Central General Hospital", "Healthcare", 10, 0.5),
        node("emergency-dispatch", "Emergency Dispatch Centre", "Emergency Services", 10, 0.7),
        node("traffic-control", "Traffic Management Centre", "Transportation", 7, 0.7),
        node("communication-tower", "Civic Communications Tower", "Communication", 8, 0.5),
        node("data-centre", "Municipal Data Centre", "Data Infrastructure", 9, 0.6),
        node("industrial-park", "Industrial Park Substation", "Industrial", 7, 0.6),
        node("rail-terminal", "Regional Rail Terminal", "Transportation", 6, 0.7),
        node("fire-station", "Central Fire Station", "Emergency Services", 9, 0.6),
        node("wastewater", "Wastewater Processing", "Water", 7, 0.6),
        node("fuel-depot", "Strategic Fuel Depot", "Industrial", 8, 0.5),
        node("public-alerts", "Public Alert Service", "Communication", 7, 0.6),
        node("logistics-hub", "Emergency Logistics Hub", "Transportation", 8, 0.6),
    ]
    edges = [
        {"source": "power-generation", "target": "power-grid", "dependency_strength": 1.0, "dependency_type": "electricity"},
        {"source": "power-grid", "target": "water-treatment", "dependency_strength": 0.8, "dependency_type": "electricity"},
        {"source": "water-treatment", "target": "water-distribution", "dependency_strength": 1.0, "dependency_type": "water"},
        {"source": "power-grid", "target": "hospital-central", "dependency_strength": 0.7, "dependency_type": "electricity"},
        {"source": "water-distribution", "target": "hospital-central", "dependency_strength": 0.4, "dependency_type": "water"},
        {"source": "communication-tower", "target": "emergency-dispatch", "dependency_strength": 0.8, "dependency_type": "communications"},
        {"source": "power-grid", "target": "communication-tower", "dependency_strength": 0.6, "dependency_type": "electricity"},
        {"source": "data-centre", "target": "emergency-dispatch", "dependency_strength": 0.7, "dependency_type": "data"},
        {"source": "emergency-dispatch", "target": "fire-station", "dependency_strength": 0.8, "dependency_type": "dispatch"},
        {"source": "communication-tower", "target": "traffic-control", "dependency_strength": 0.6, "dependency_type": "communications"},
        {"source": "power-grid", "target": "traffic-control", "dependency_strength": 0.5, "dependency_type": "electricity"},
        {"source": "power-grid", "target": "data-centre", "dependency_strength": 0.8, "dependency_type": "electricity"},
        {"source": "power-grid", "target": "industrial-park", "dependency_strength": 0.9, "dependency_type": "electricity"},
        {"source": "power-grid", "target": "rail-terminal", "dependency_strength": 0.6, "dependency_type": "electricity"},
        {"source": "fuel-depot", "target": "logistics-hub", "dependency_strength": 0.7, "dependency_type": "fuel"},
        {"source": "rail-terminal", "target": "logistics-hub", "dependency_strength": 0.5, "dependency_type": "transport"},
        {"source": "data-centre", "target": "public-alerts", "dependency_strength": 0.8, "dependency_type": "data"},
        {"source": "emergency-dispatch", "target": "public-alerts", "dependency_strength": 0.4, "dependency_type": "emergency-messaging"},
        {"source": "power-grid", "target": "wastewater", "dependency_strength": 0.8, "dependency_type": "electricity"},
    ]
    return NetworkDefinition(nodes=nodes, edges=edges)


class NetworkStore:
    """Process-local authoritative network store for the Day 3 API.

    The existing Day 1 project had no persistence layer. This store provides
    request-safe CRUD and reload persistence within the running backend while
    keeping the Day 2 NetworkDefinition as the single graph representation.
    """

    def __init__(self, initial: NetworkDefinition | None = None) -> None:
        self._lock = RLock()
        self._network = initial or _sample_network()

    def get(self) -> NetworkDefinition:
        with self._lock:
            return NetworkDefinition.model_validate(deepcopy(self._network.model_dump()))

    def replace(self, network: NetworkDefinition) -> NetworkDefinition:
        self._validate(network)
        with self._lock:
            self._network = NetworkDefinition.model_validate(network.model_dump())
            return self.get()

    def create_node(self, node: InfrastructureNode) -> InfrastructureNode:
        with self._lock:
            if any(existing.id == node.id for existing in self._network.nodes):
                raise GraphValidationError([f"Duplicate node ID: {node.id}"])
            candidate = NetworkDefinition(nodes=[*self._network.nodes, node], edges=self._network.edges)
            self._validate(candidate)
            self._network = candidate
            return node

    def update_node(self, node_id: str, update: InfrastructureNodeUpdate) -> InfrastructureNode:
        with self._lock:
            index = next((index for index, node in enumerate(self._network.nodes) if node.id == node_id), None)
            if index is None:
                raise KeyError(node_id)
            changed = self._network.nodes[index].model_copy(update=update.model_dump(exclude_unset=True))
            nodes = list(self._network.nodes)
            nodes[index] = changed
            self._validate(NetworkDefinition(nodes=nodes, edges=self._network.edges))
            self._network = NetworkDefinition(nodes=nodes, edges=self._network.edges)
            return changed

    def delete_node(self, node_id: str) -> None:
        with self._lock:
            if not any(node.id == node_id for node in self._network.nodes):
                raise KeyError(node_id)
            self._network = NetworkDefinition(nodes=[node for node in self._network.nodes if node.id != node_id], edges=[edge for edge in self._network.edges if edge.source != node_id and edge.target != node_id])

    def create_edge(self, edge: DependencyEdge) -> DependencyEdge:
        with self._lock:
            if any(existing.source == edge.source and existing.target == edge.target for existing in self._network.edges):
                raise GraphValidationError([f"Duplicate dependency edge: {edge.source} -> {edge.target}"])
            candidate = NetworkDefinition(nodes=self._network.nodes, edges=[*self._network.edges, edge])
            self._validate(candidate)
            self._network = candidate
            return edge

    def delete_edge(self, source: str, target: str) -> None:
        with self._lock:
            remaining = [edge for edge in self._network.edges if not (edge.source == source and edge.target == target)]
            if len(remaining) == len(self._network.edges):
                raise KeyError(f"{source}->{target}")
            self._network = NetworkDefinition(nodes=self._network.nodes, edges=remaining)

    def _validate(self, network: NetworkDefinition) -> None:
        errors = validate_network(network)
        if errors:
            raise GraphValidationError(errors)


network_store = NetworkStore()
