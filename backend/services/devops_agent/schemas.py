"""Pydantic contracts for the devops_agent service."""
from typing import Any, Literal

from pydantic import BaseModel, Field


class DevOpsAgentHealthResponse(BaseModel):
    status: str = "ok"
    service: str = "devops_agent"
    enabled: bool


class DevOpsAgentRunRequest(BaseModel):
    objective: str = Field(..., min_length=1)
    context: dict[str, Any] = Field(default_factory=dict)
    dry_run: bool = True


class DevOpsAgentRunResponse(BaseModel):
    status: Literal["completed"]
    pipeline_yaml: str
    dockerfile: str
    deployment_yaml: str
    security_notes: list[str] = Field(default_factory=list)
    validation_errors: list[str] = Field(default_factory=list)
    steps: list[dict[str, Any]] = Field(default_factory=list)
