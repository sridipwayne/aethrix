from pydantic import BaseModel, Field

from backend.app.schemas.network import NetworkDefinition, NodeStatus


class SimulationRequest(NetworkDefinition):
    initial_failure_node_ids: list[str] = Field(default_factory=list)


class SimulationEvent(BaseModel):
    event_id: str
    round_number: int = Field(ge=0)
    node_id: str
    node_name: str
    previous_status: NodeStatus
    new_status: NodeStatus
    event_type: str
    reason: str
    failed_dependency_ratio: float = Field(ge=0, le=1)


class NodeStatusResult(BaseModel):
    node_id: str
    node_name: str
    status: NodeStatus


class ImpactAnalytics(BaseModel):
    total_nodes: int = Field(ge=0)
    healthy_nodes: int = Field(ge=0)
    degraded_nodes: int = Field(ge=0)
    failed_nodes: int = Field(ge=0)
    impacted_nodes: int = Field(ge=0)
    impacted_percentage: float = Field(ge=0, le=100)
    maximum_propagation_depth: int = Field(ge=0)
    initial_failure_count: int = Field(ge=0)
    criticality_weighted_impact: float = Field(ge=0)
    resilience_score: float = Field(ge=0, le=100)


class SimulationResponse(BaseModel):
    simulation_id: str
    initial_failures: list[str]
    final_node_statuses: list[NodeStatusResult]
    events: list[SimulationEvent]
    impact: ImpactAnalytics
    propagation_depth: int = Field(ge=0)
    status: str


class SimulationHistoryItem(BaseModel):
    simulation_id: str
    initial_failures: list[str]
    status: str
    event_count: int = Field(ge=0)
    affected_nodes: int = Field(ge=0)
    resilience_score: float = Field(ge=0, le=100)


class SimulationHistoryResponse(BaseModel):
    simulations: list[SimulationHistoryItem]
