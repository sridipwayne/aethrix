from threading import RLock

from backend.app.engine.simulation import run_simulation
from backend.app.schemas.simulation import SimulationHistoryItem, SimulationHistoryResponse, SimulationRequest, SimulationResponse


class SimulationStore:
    """Thread-safe in-process simulation history.

    Day 1 established no database repository. Keeping complete immutable response
    snapshots here gives the control room stable retrieval endpoints without
    mutating the authoritative infrastructure network.
    """

    def __init__(self) -> None:
        self._lock = RLock()
        self._results: dict[str, SimulationResponse] = {}
        self._order: list[str] = []

    def run(self, request: SimulationRequest) -> SimulationResponse:
        result = run_simulation(request)
        with self._lock:
            self._results[result.simulation_id] = result.model_copy(deep=True)
            self._order.append(result.simulation_id)
        return result

    def get(self, simulation_id: str) -> SimulationResponse:
        with self._lock:
            result = self._results.get(simulation_id)
            if result is None:
                raise KeyError(simulation_id)
            return result.model_copy(deep=True)

    def list(self) -> SimulationHistoryResponse:
        with self._lock:
            items = [self._results[simulation_id] for simulation_id in reversed(self._order)]
            return SimulationHistoryResponse(simulations=[SimulationHistoryItem(simulation_id=item.simulation_id, initial_failures=item.initial_failures, status=item.status, event_count=len(item.events), affected_nodes=item.impact.impacted_nodes, resilience_score=item.impact.resilience_score) for item in items])


simulation_store = SimulationStore()
