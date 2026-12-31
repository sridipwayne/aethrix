from uuid import uuid4

from backend.app.engine.graph_builder import build_graph
from backend.app.engine.metrics import calculate_impact
from backend.app.engine.propagation import propagate_failures
from backend.app.schemas.simulation import SimulationRequest, SimulationResponse, NodeStatusResult


def run_simulation(request: SimulationRequest) -> SimulationResponse:
    graph = build_graph(request)
    result = propagate_failures(graph, request.initial_failure_node_ids)
    impact = calculate_impact(result.graph, result.initial_failure_node_ids)
    statuses = [NodeStatusResult(node_id=node_id, node_name=result.graph.nodes[node_id]["name"], status=data["status"]) for node_id, data in sorted(result.graph.nodes(data=True))]
    return SimulationResponse(simulation_id=f"sim-{uuid4().hex}", initial_failures=result.initial_failures, final_node_statuses=statuses, events=result.events, impact=impact, propagation_depth=impact.maximum_propagation_depth, status="completed")
