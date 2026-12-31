from __future__ import annotations

from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4

from backend.app.engine.graph_builder import GraphValidationError, validate_network
from backend.app.schemas.network import NetworkDefinition
from backend.app.schemas.scenario import ComparisonMetric, ExecutionSummary, Intervention, ScenarioComparisonResponse, ScenarioCreate, ScenarioExecutionResponse, ScenarioListResponse, ScenarioResponse, ScenarioUpdate
from backend.app.schemas.simulation import SimulationRequest
from backend.app.services.simulations import simulation_store


class ScenarioStore:
    """Process-local scenario configuration and execution history store."""

    def __init__(self) -> None:
        self._lock = RLock()
        self._scenarios: dict[str, ScenarioResponse] = {}
        self._executions: dict[str, ScenarioExecutionResponse] = {}
        self._order: list[str] = []

    def create(self, request: ScenarioCreate) -> ScenarioResponse:
        self._validate_config(request.network, request.initial_failure_node_ids, request.interventions)
        now = datetime.now(timezone.utc)
        scenario = ScenarioResponse(scenario_id=f"scenario-{uuid4().hex}", created_at=now, updated_at=now, **request.model_dump())
        with self._lock:
            self._scenarios[scenario.scenario_id] = scenario
            self._order.append(scenario.scenario_id)
        return scenario.model_copy(deep=True)

    def list(self) -> ScenarioListResponse:
        with self._lock:
            return ScenarioListResponse(scenarios=[self._scenarios[scenario_id].model_copy(deep=True) for scenario_id in self._order])

    def get(self, scenario_id: str) -> ScenarioResponse:
        with self._lock:
            scenario = self._scenarios.get(scenario_id)
            if scenario is None:
                raise KeyError(scenario_id)
            return scenario.model_copy(deep=True)

    def update(self, scenario_id: str, update: ScenarioUpdate) -> ScenarioResponse:
        with self._lock:
            current = self._get_locked(scenario_id)
            values = update.model_dump(exclude_unset=True)
            network = current.network
            initial_failures = values.get("initial_failure_node_ids", current.initial_failure_node_ids)
            interventions = values.get("interventions", current.interventions)
            self._validate_config(network, initial_failures, interventions)
            changed = current.model_copy(update={**values, "updated_at": datetime.now(timezone.utc)}, deep=True)
            self._scenarios[scenario_id] = changed
            return changed.model_copy(deep=True)

    def delete(self, scenario_id: str) -> None:
        with self._lock:
            if scenario_id not in self._scenarios:
                raise KeyError(scenario_id)
            del self._scenarios[scenario_id]
            self._order.remove(scenario_id)
            for execution_id in [key for key, value in self._executions.items() if value.scenario_id == scenario_id]:
                del self._executions[execution_id]

    def duplicate(self, scenario_id: str) -> ScenarioResponse:
        original = self.get(scenario_id)
        return self.create(ScenarioCreate(name=f"{original.name} copy", description=original.description, network=original.network, initial_failure_node_ids=original.initial_failure_node_ids, interventions=original.interventions))

    def run(self, scenario_id: str, variant: str) -> ScenarioExecutionResponse:
        scenario = self.get(scenario_id)
        network = scenario.network.model_copy(deep=True)
        interventions = scenario.interventions if variant == "intervention" else []
        if variant == "intervention" and not interventions:
            raise ValueError("An intervention scenario requires at least one intervention")
        modified_network = self._apply_interventions(network, interventions)
        request = SimulationRequest(nodes=modified_network.nodes, edges=modified_network.edges, initial_failure_node_ids=scenario.initial_failure_node_ids)
        simulation = simulation_store.run(request)
        execution_id = f"execution-{uuid4().hex}"
        execution = ScenarioExecutionResponse(execution_id=execution_id, scenario_id=scenario_id, variant=variant, created_at=datetime.now(timezone.utc), interventions_applied=interventions, simulation=simulation)
        summary = ExecutionSummary(execution_id=execution_id, variant=variant, created_at=execution.created_at, simulation_id=simulation.simulation_id, event_count=len(simulation.events), impacted_nodes=simulation.impact.impacted_nodes, resilience_score=simulation.impact.resilience_score)
        with self._lock:
            self._executions[execution_id] = execution
            current = self._get_locked(scenario_id)
            self._scenarios[scenario_id] = current.model_copy(update={"updated_at": execution.created_at, "executions": [*current.executions, summary]}, deep=True)
        return execution.model_copy(deep=True)

    def get_execution(self, execution_id: str) -> ScenarioExecutionResponse:
        with self._lock:
            execution = self._executions.get(execution_id)
            if execution is None:
                raise KeyError(execution_id)
            return execution.model_copy(deep=True)

    def compare(self, baseline_execution_id: str, intervention_execution_id: str) -> ScenarioComparisonResponse:
        baseline = self.get_execution(baseline_execution_id)
        intervention = self.get_execution(intervention_execution_id)
        if baseline.variant != "baseline" or intervention.variant != "intervention":
            raise ValueError("Comparison requires one baseline and one intervention execution")
        if baseline.scenario_id != intervention.scenario_id:
            raise ValueError("Executions must belong to the same scenario")
        b = baseline.simulation.impact
        i = intervention.simulation.impact
        raw = {"failed_nodes": (b.failed_nodes, i.failed_nodes), "degraded_nodes": (b.degraded_nodes, i.degraded_nodes), "impacted_nodes": (b.impacted_nodes, i.impacted_nodes), "impacted_percentage": (b.impacted_percentage, i.impacted_percentage), "propagation_depth": (float(b.maximum_propagation_depth), float(i.maximum_propagation_depth)), "event_count": (float(len(baseline.simulation.events)), float(len(intervention.simulation.events))), "resilience_score": (b.resilience_score, i.resilience_score)}
        metrics = {name: ComparisonMetric(baseline=before, intervention=after, delta=after - before, percent_delta=None if before == 0 else (after - before) / abs(before) * 100) for name, (before, after) in raw.items()}
        improved = i.failed_nodes <= b.failed_nodes and i.degraded_nodes <= b.degraded_nodes and i.resilience_score >= b.resilience_score and (i.failed_nodes < b.failed_nodes or i.degraded_nodes < b.degraded_nodes or i.resilience_score > b.resilience_score)
        return ScenarioComparisonResponse(baseline_execution_id=baseline_execution_id, intervention_execution_id=intervention_execution_id, improved=improved, metrics=metrics)

    def _get_locked(self, scenario_id: str) -> ScenarioResponse:
        scenario = self._scenarios.get(scenario_id)
        if scenario is None:
            raise KeyError(scenario_id)
        return scenario

    @staticmethod
    def _validate_config(network: NetworkDefinition, initial_failures: list[str], interventions: list[Intervention]) -> None:
        errors = validate_network(network)
        node_ids = {node.id for node in network.nodes}
        errors.extend(f"Unknown initial failure node: {node_id}" for node_id in initial_failures if node_id not in node_ids)
        for intervention in interventions:
            if intervention.intervention_type == "component_hardening" and intervention.target_node_id not in node_ids:
                errors.append(f"Unknown hardening target: {intervention.target_node_id}")
            if intervention.intervention_type == "dependency_isolation":
                if intervention.source_node_id not in node_ids or intervention.dependency_target_id not in node_ids:
                    errors.append("Isolation source and target must exist")
                elif not any(edge.source == intervention.source_node_id and edge.target == intervention.dependency_target_id for edge in network.edges):
                    errors.append(f"Dependency does not exist: {intervention.source_node_id} -> {intervention.dependency_target_id}")
        if errors:
            raise GraphValidationError(errors)

    @classmethod
    def _apply_interventions(cls, network: NetworkDefinition, interventions: list[Intervention]) -> NetworkDefinition:
        cls._validate_config(network, [], interventions)
        nodes = [node.model_copy(deep=True) for node in network.nodes]
        edges = [edge.model_copy(deep=True) for edge in network.edges]
        for intervention in interventions:
            if intervention.intervention_type == "component_hardening":
                for index, node in enumerate(nodes):
                    if node.id == intervention.target_node_id:
                        nodes[index] = node.model_copy(update={"vulnerability_threshold": min(1.0, node.vulnerability_threshold + (intervention.threshold_increase or 0))})
            elif intervention.intervention_type == "dependency_isolation":
                edges = [edge for edge in edges if not (edge.source == intervention.source_node_id and edge.target == intervention.dependency_target_id)]
        return NetworkDefinition(nodes=nodes, edges=edges)


scenario_store = ScenarioStore()
