from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class NodeStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILED = "failed"


class InfrastructureCategory(StrEnum):
    POWER = "Power"
    WATER = "Water"
    TRANSPORTATION = "Transportation"
    COMMUNICATION = "Communication"
    HEALTHCARE = "Healthcare"
    EMERGENCY_SERVICES = "Emergency Services"
    INDUSTRIAL = "Industrial"
    DATA_INFRASTRUCTURE = "Data Infrastructure"
    OTHER = "Other"


class InfrastructureNode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    name: str = Field(min_length=1, max_length=200)
    category: InfrastructureCategory
    criticality: int = Field(ge=1, le=10)
    vulnerability_threshold: float = Field(gt=0, le=1)
    status: NodeStatus = NodeStatus.HEALTHY
    metadata: dict[str, Any] = Field(default_factory=dict)


class DependencyEdge(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = Field(min_length=1, max_length=100)
    target: str = Field(min_length=1, max_length=100)
    dependency_strength: float = Field(gt=0, le=1)
    dependency_type: str | None = Field(default=None, max_length=100)


class NetworkDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nodes: list[InfrastructureNode] = Field(default_factory=list)
    edges: list[DependencyEdge] = Field(default_factory=list)


class InfrastructureNodeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: InfrastructureCategory | None = None
    criticality: int | None = Field(default=None, ge=1, le=10)
    vulnerability_threshold: float | None = Field(default=None, gt=0, le=1)
    status: NodeStatus | None = None
    metadata: dict[str, Any] | None = None


class NodeDetails(BaseModel):
    node: InfrastructureNode
    incoming: list[DependencyEdge]
    outgoing: list[DependencyEdge]


class NetworkValidationResponse(BaseModel):
    valid: bool
    errors: list[str]
    node_count: int = Field(ge=0)
    edge_count: int = Field(ge=0)
    has_cycles: bool
    categories: list[str]
