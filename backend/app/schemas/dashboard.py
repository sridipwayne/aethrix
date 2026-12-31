from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DashboardSummary(BaseModel):
    model_config = ConfigDict(strict=True)
    data_source: Literal["demonstration"] = "demonstration"
    total_nodes: int = Field(ge=0)
    healthy_nodes: int = Field(ge=0)
    degraded_nodes: int = Field(ge=0)
    failed_nodes: int = Field(ge=0)
    network_health: float = Field(ge=0, le=100)


class ActivityEvent(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str
    timestamp: datetime
    title: str
    detail: str
    severity: Literal["info", "warning", "critical"]


class ActivityResponse(BaseModel):
    data_source: Literal["demonstration"] = "demonstration"
    events: list[ActivityEvent]
