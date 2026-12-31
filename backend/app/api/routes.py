from fastapi import APIRouter, HTTPException, status
import networkx as nx

from backend.app.engine.graph_builder import GraphValidationError, build_graph, validate_network
from backend.app.engine.simulation import run_simulation
from backend.app.schemas.dashboard import ActivityResponse, DashboardSummary
from backend.app.schemas.network import NetworkDefinition, NetworkValidationResponse
from backend.app.schemas.simulation import SimulationRequest, SimulationResponse
from backend.app.services.dashboard import get_activity, get_summary

router = APIRouter()


@router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aethrix-api"}


@router.get("/dashboard/summary", response_model=DashboardSummary, tags=["dashboard"])
def dashboard_summary() -> DashboardSummary:
    return get_summary()


@router.get("/dashboard/activity", response_model=ActivityResponse, tags=["dashboard"])
def dashboard_activity() -> ActivityResponse:
    return get_activity()


@router.post("/networks/validate", response_model=NetworkValidationResponse, tags=["networks"])
def validate_network_endpoint(network: NetworkDefinition) -> NetworkValidationResponse:
    errors = validate_network(network)
    try:
        graph = build_graph(network)
        has_cycles = not nx.is_directed_acyclic_graph(graph)
    except GraphValidationError:
        has_cycles = False
    return NetworkValidationResponse(valid=not errors, errors=errors, node_count=len(network.nodes), edge_count=len(network.edges), has_cycles=has_cycles, categories=sorted({node.category for node in network.nodes}))


@router.post("/simulations/run", response_model=SimulationResponse, status_code=status.HTTP_200_OK, tags=["simulations"])
def run_simulation_endpoint(request: SimulationRequest) -> SimulationResponse:
    try:
        return run_simulation(request)
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/simulations/example-network", response_model=NetworkDefinition, tags=["simulations"])
def example_network() -> NetworkDefinition:
    return NetworkDefinition(
        nodes=[
            {"id": "power-north", "name": "North Power Station", "category": "Power", "criticality": 10, "vulnerability_threshold": 0.5, "metadata": {"sample": True}},
            {"id": "water-central", "name": "Central Water Treatment", "category": "Water", "criticality": 8, "vulnerability_threshold": 0.6, "metadata": {"sample": True}},
            {"id": "hospital-east", "name": "East Regional Hospital", "category": "Healthcare", "criticality": 10, "vulnerability_threshold": 0.5, "metadata": {"sample": True}},
            {"id": "emergency-east", "name": "East Emergency Dispatch", "category": "Emergency Services", "criticality": 9, "vulnerability_threshold": 0.7, "metadata": {"sample": True}},
            {"id": "comms-core", "name": "Core Communications Hub", "category": "Communication", "criticality": 7, "vulnerability_threshold": 0.5, "metadata": {"sample": True}},
            {"id": "traffic-east", "name": "East Traffic Control", "category": "Transportation", "criticality": 6, "vulnerability_threshold": 0.75, "metadata": {"sample": True}},
        ],
        edges=[
            {"source": "power-north", "target": "water-central", "dependency_strength": 0.8, "dependency_type": "electricity"},
            {"source": "power-north", "target": "hospital-east", "dependency_strength": 0.7, "dependency_type": "electricity"},
            {"source": "water-central", "target": "hospital-east", "dependency_strength": 0.4, "dependency_type": "water"},
            {"source": "power-north", "target": "comms-core", "dependency_strength": 0.6, "dependency_type": "electricity"},
            {"source": "comms-core", "target": "emergency-east", "dependency_strength": 0.8, "dependency_type": "communications"},
            {"source": "power-north", "target": "traffic-east", "dependency_strength": 0.5, "dependency_type": "electricity"},
            {"source": "comms-core", "target": "traffic-east", "dependency_strength": 0.4, "dependency_type": "communications"},
        ],
    )
