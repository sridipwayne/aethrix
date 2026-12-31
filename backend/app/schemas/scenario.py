from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.schemas.network import NetworkDefinition
from backend.app.schemas.simulation import SimulationResponse


class Intervention(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(default_factory=lambda: f"int-{uuid4().hex[:10]}")
    name: str = Field(min_length=1, max_length=120)
    intervention_type: Literal["component_hardening", "dependency_isolation"]
    target_node_id: str | None = None
    source_node_id: str | None = None
    target_dependency_id: str | None = None
    dependency_target_id: str | None = None
    threshold_increase: float | None = Field(default=None, gt=0, le=0.99)
    description: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def validate_configuration(self) -> "Intervention":
        if self.intervention_type == "component_hardening" and (not self.target_node_id or self.threshold_increase is None):
            raise ValueError("component_hardening requires target_node_id and threshold_increase")
        if self.intervention_type == "dependency_isolation" and (not self.source_node_id or not self.dependency_target_id):
            raise ValueError("dependency_isolation requires source_node_id and dependency_target_id")
        return self


class ScenarioCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=1000)
    network: NetworkDefinition
    initial_failure_node_ids: list[str] = Field(min_length=1)
    interventions: list[Intervention] = Field(default_factory=list)


class ScenarioUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    initial_failure_node_ids: list[str] | None = Field(default=None, min_length=1)
    interventions: list[Intervention] | None = None


class ExecutionSummary(BaseModel):
    execution_id: str
    variant: Literal["baseline", "intervention"]
    created_at: datetime
    simulation_id: str
    event_count: int = Field(ge=0)
    impacted_nodes: int = Field(ge=0)
    resilience_score: float = Field(ge=0, le=100)


class ScenarioResponse(ScenarioCreate):
    scenario_id: str
    created_at: datetime
    updated_at: datetime
    executions: list[ExecutionSummary] = Field(default_factory=list)


class ScenarioListResponse(BaseModel):
    scenarios: list[ScenarioResponse]


class ScenarioRunRequest(BaseModel):
    variant: Literal["baseline", "intervention"]


class ScenarioExecutionResponse(BaseModel):
    execution_id: str
    scenario_id: str
    variant: Literal["baseline", "intervention"]
    created_at: datetime
    interventions_applied: list[Intervention]
    simulation: SimulationResponse


class ComparisonMetric(BaseModel):
    baseline: float
    intervention: float
    delta: float
    percent_delta: float | None = None


class ScenarioComparisonResponse(BaseModel):
    baseline_execution_id: str
    intervention_execution_id: str
    improved: bool
    metrics: dict[str, ComparisonMetric]


class ScenarioCompareRequest(BaseModel):
    baseline_execution_id: str = Field(min_length=1)
    intervention_execution_id: str = Field(min_length=1)
