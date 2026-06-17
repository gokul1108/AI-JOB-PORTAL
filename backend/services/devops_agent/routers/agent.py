"""Router skeleton for devops_agent endpoints."""
from fastapi import APIRouter, Depends, status

from common.config import DEVOPS_AGENT_ENABLED
from common.security import require_recruiter

from ..schemas import (
    DevOpsAgentHealthResponse,
    DevOpsAgentRunRequest,
    DevOpsAgentRunResponse,
)
from ..service import DevOpsAgentService

router = APIRouter(prefix="/devops", tags=["devops-agent"])
service = DevOpsAgentService()


@router.get("/health", response_model=DevOpsAgentHealthResponse)
def health():
    return DevOpsAgentHealthResponse(enabled=DEVOPS_AGENT_ENABLED)


@router.post(
    "/runs",
    response_model=DevOpsAgentRunResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def create_run(
    body: DevOpsAgentRunRequest,
    recruiter=Depends(require_recruiter),
):
    return service.create_run(body, recruiter)
