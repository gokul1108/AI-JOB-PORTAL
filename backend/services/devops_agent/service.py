"""Service layer for executing the devops_agent graph."""
from uuid import uuid4

from .agent_graph import run_devops_agent
from .schemas import DevOpsAgentRunRequest, DevOpsAgentRunResponse


class DevOpsAgentService:
    def create_run(self, request: DevOpsAgentRunRequest, actor: dict) -> DevOpsAgentRunResponse:
        run_id = str(uuid4())
        final_state = run_devops_agent(
            {
                "run_id": run_id,
                "requester_id": actor["user_id"],
                "requester_email": actor.get("email"),
                "objective": request.objective,
                "context": request.context,
                "dry_run": request.dry_run,
                "status": "started",
                "steps": [],
                "errors": [],
            }
        )
        result = final_state.get("result", {})
        return DevOpsAgentRunResponse(
            status="completed",
            pipeline_yaml=result.get("pipeline_yaml", ""),
            dockerfile=result.get("dockerfile", ""),
            deployment_yaml=result.get("deployment_yaml", ""),
            security_notes=result.get("security_notes", []),
            validation_errors=result.get("validation_errors", []),
            steps=final_state.get("steps", []),
        )
