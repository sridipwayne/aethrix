from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import Response
import networkx as nx

from backend.app.engine.graph_builder import GraphValidationError, build_graph, validate_network
from backend.app.schemas.dashboard import ActivityResponse, DashboardSummary
from backend.app.schemas.network import DependencyEdge, InfrastructureNode, InfrastructureNodeUpdate, NetworkDefinition, NetworkValidationResponse, NodeDetails
from backend.app.schemas.simulation import SimulationEvent, SimulationHistoryResponse, SimulationRequest, SimulationResponse
from backend.app.schemas.scenario import ScenarioCompareRequest, ScenarioComparisonResponse, ScenarioCreate, ScenarioExecutionResponse, ScenarioListResponse, ScenarioResponse, ScenarioRunRequest, ScenarioUpdate
from backend.app.services.dashboard import get_activity, get_summary
from backend.app.services.network import network_store
from backend.app.services.simulations import simulation_store
from backend.app.services.scenarios import scenario_store
from backend.app.services.reporting import comparison_csv, comparison_pdf, network_analytics, simulation_analytics, simulation_csv, simulation_pdf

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


@router.get("/network", response_model=NetworkDefinition, tags=["network"])
def get_network() -> NetworkDefinition:
    return network_store.get()


@router.get("/network/nodes/{node_id}", response_model=NodeDetails, tags=["network"])
def get_node(node_id: str) -> NodeDetails:
    network = network_store.get()
    node = next((item for item in network.nodes if item.id == node_id), None)
    if node is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Node not found: {node_id}")
    return NodeDetails(node=node, incoming=[edge for edge in network.edges if edge.target == node_id], outgoing=[edge for edge in network.edges if edge.source == node_id])


@router.post("/network/nodes", response_model=InfrastructureNode, status_code=status.HTTP_201_CREATED, tags=["network"])
def create_network_node(node: InfrastructureNode) -> InfrastructureNode:
    try:
        return network_store.create_node(node)
    except GraphValidationError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.put("/network/nodes/{node_id}", response_model=InfrastructureNode, tags=["network"])
def update_network_node(node_id: str, update: InfrastructureNodeUpdate) -> InfrastructureNode:
    try:
        return network_store.update_node(node_id, update)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Node not found: {node_id}") from exc
    except GraphValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/network/nodes/{node_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["network"])
def delete_network_node(node_id: str) -> None:
    try:
        network_store.delete_node(node_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Node not found: {node_id}") from exc


@router.post("/network/edges", response_model=DependencyEdge, status_code=status.HTTP_201_CREATED, tags=["network"])
def create_network_edge(edge: DependencyEdge) -> DependencyEdge:
    try:
        return network_store.create_edge(edge)
    except GraphValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/network/edges/{source}/{target}", status_code=status.HTTP_204_NO_CONTENT, tags=["network"])
def delete_network_edge(source: str, target: str) -> None:
    try:
        network_store.delete_edge(source, target)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dependency edge not found: {source} -> {target}") from exc


@router.post("/networks/validate", response_model=NetworkValidationResponse, tags=["networks"])
def validate_network_endpoint(network: NetworkDefinition) -> NetworkValidationResponse:
    errors = validate_network(network)
    try:
        graph = build_graph(network)
        has_cycles = not nx.is_directed_acyclic_graph(graph)
    except GraphValidationError:
        has_cycles = False
    return NetworkValidationResponse(valid=not errors, errors=errors, node_count=len(network.nodes), edge_count=len(network.edges), has_cycles=has_cycles, categories=sorted({node.category.value for node in network.nodes}))


@router.post("/simulations/run", response_model=SimulationResponse, status_code=status.HTTP_200_OK, tags=["simulations"])
def run_simulation_endpoint(request: SimulationRequest) -> SimulationResponse:
    try:
        return simulation_store.run(request)
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post("/simulations", response_model=SimulationResponse, status_code=status.HTTP_201_CREATED, tags=["simulations"])
def create_simulation(request: SimulationRequest) -> SimulationResponse:
    try:
        return simulation_store.run(request)
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/simulations", response_model=SimulationHistoryResponse, tags=["simulations"])
def list_simulations() -> SimulationHistoryResponse:
    return simulation_store.list()


@router.get("/simulations/example-network", response_model=NetworkDefinition, tags=["simulations"])
def example_network() -> NetworkDefinition:
    return network_store.get()


@router.get("/simulations/{simulation_id}", response_model=SimulationResponse, tags=["simulations"])
def get_simulation(simulation_id: str) -> SimulationResponse:
    try:
        return simulation_store.get(simulation_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc

@router.get("/simulations/{simulation_id}/events", response_model=list[SimulationEvent], tags=["simulations"])
def get_simulation_events(simulation_id: str) -> list[SimulationEvent]:
    try:
        return simulation_store.get(simulation_id).events
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc
@router.get("/simulations/{simulation_id}/results", response_model=SimulationResponse, tags=["simulations"])
def get_simulation_results(simulation_id: str) -> SimulationResponse:
    try:
        return simulation_store.get(simulation_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc


@router.get("/simulations/{simulation_id}/analytics", tags=["analytics"])
def get_simulation_analytics(simulation_id: str) -> dict:
    try:
        result = simulation_store.get(simulation_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc
    return simulation_analytics(result, network_store.get())


@router.get("/simulations/{simulation_id}/report/csv", tags=["reports"])
def get_simulation_csv(simulation_id: str) -> Response:
    try:
        result = simulation_store.get(simulation_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc
    return Response(content=simulation_csv(result), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="aethrix-{simulation_id}.csv"'})


@router.get("/simulations/{simulation_id}/report/pdf", tags=["reports"])
def get_simulation_pdf(simulation_id: str) -> Response:
    try:
        result = simulation_store.get(simulation_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Simulation not found: {simulation_id}") from exc
    return Response(content=simulation_pdf(result, network_store.get()), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="aethrix-{simulation_id}.pdf"'})


@router.get("/analytics/network", tags=["analytics"])
def get_network_analytics() -> dict:
    return network_analytics(network_store.get())


@router.post("/scenarios", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED, tags=["scenarios"])
def create_scenario(request: ScenarioCreate) -> ScenarioResponse:
    try:
        return scenario_store.create(request)
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/scenarios", response_model=ScenarioListResponse, tags=["scenarios"])
def list_scenarios() -> ScenarioListResponse:
    return scenario_store.list()


@router.get("/scenarios/{scenario_id}", response_model=ScenarioResponse, tags=["scenarios"])
def get_scenario(scenario_id: str) -> ScenarioResponse:
    try:
        return scenario_store.get(scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc


@router.put("/scenarios/{scenario_id}", response_model=ScenarioResponse, tags=["scenarios"])
def update_scenario(scenario_id: str, request: ScenarioUpdate) -> ScenarioResponse:
    try:
        return scenario_store.update(scenario_id, request)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/scenarios/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["scenarios"])
def delete_scenario(scenario_id: str) -> None:
    try:
        scenario_store.delete(scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc


@router.post("/scenarios/{scenario_id}/duplicate", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED, tags=["scenarios"])
def duplicate_scenario(scenario_id: str) -> ScenarioResponse:
    try:
        return scenario_store.duplicate(scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc


@router.post("/scenarios/{scenario_id}/run", response_model=ScenarioExecutionResponse, status_code=status.HTTP_201_CREATED, tags=["scenarios"])
def run_scenario(scenario_id: str, request: ScenarioRunRequest) -> ScenarioExecutionResponse:
    try:
        return scenario_store.run(scenario_id, request.variant)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc
    except (GraphValidationError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/scenarios/{scenario_id}/executions", response_model=list[ScenarioExecutionResponse], tags=["scenarios"])
def list_scenario_executions(scenario_id: str) -> list[ScenarioExecutionResponse]:
    try:
        scenario_store.get(scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc
    return [scenario_store.get_execution(summary.execution_id) for summary in scenario_store.get(scenario_id).executions]


@router.post("/scenarios/compare", response_model=ScenarioComparisonResponse, tags=["scenarios"])
def compare_scenarios(request: ScenarioCompareRequest) -> ScenarioComparisonResponse:
    try:
        return scenario_store.compare(request.baseline_execution_id, request.intervention_execution_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Execution not found: {exc.args[0]}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/scenarios/{scenario_id}/report/pdf", tags=["reports"])
def get_scenario_pdf(scenario_id: str) -> Response:
    try:
        scenario = scenario_store.get(scenario_id)
        executions = [scenario_store.get_execution(item.execution_id) for item in scenario.executions]
        baseline = next((item for item in executions if item.variant == "baseline"), None)
        intervention = next((item for item in executions if item.variant == "intervention"), None)
        if baseline is None or intervention is None:
            raise ValueError("A scenario comparison report requires completed baseline and intervention executions")
        comparison = scenario_store.compare(baseline.execution_id, intervention.execution_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return Response(content=comparison_pdf(comparison), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="aethrix-{scenario_id}-comparison.pdf"'})


@router.get("/scenarios/{scenario_id}/report/csv", tags=["reports"])
def get_scenario_csv(scenario_id: str) -> Response:
    try:
        scenario = scenario_store.get(scenario_id)
        executions = [scenario_store.get_execution(item.execution_id) for item in scenario.executions]
        baseline = next((item for item in executions if item.variant == "baseline"), None)
        intervention = next((item for item in executions if item.variant == "intervention"), None)
        if baseline is None or intervention is None:
            raise ValueError("A scenario comparison export requires completed baseline and intervention executions")
        comparison = scenario_store.compare(baseline.execution_id, intervention.execution_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Scenario not found: {scenario_id}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return Response(content=comparison_csv(comparison), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="aethrix-{scenario_id}-comparison.csv"'})


