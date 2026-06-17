"""Groq-powered LangGraph workflow for the devops_agent service."""
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from . import llm_service


class DevOpsAgentState(TypedDict, total=False):
    run_id: str
    requester_id: int
    requester_email: str | None
    objective: str
    context: dict[str, Any]
    dry_run: bool
    analysis: dict[str, Any]
    project_type: str
    ci_platform: str
    deployment_target: str
    pipeline_yaml: str
    dockerfile: str
    deployment_yaml: str
    security_notes: list[str]
    validation_errors: list[str]
    status: str
    steps: list[dict[str, Any]]
    result: dict[str, Any]
    errors: list[str]


def _append_step(state: DevOpsAgentState, name: str) -> list[dict[str, Any]]:
    return [*state.get("steps", []), {"name": name, "status": "completed"}]


def analyze_request(state: DevOpsAgentState) -> dict:
    analysis = llm_service.analyze_request(
        objective=state.get("objective", ""),
        context=state.get("context", {}),
    )
    return {
        "analysis": analysis,
        "project_type": analysis["project_type"],
        "ci_platform": analysis["ci_platform"],
        "deployment_target": analysis["deployment_target"],
        "status": "request_analyzed",
        "steps": _append_step(state, "analyze_request"),
    }


def detect_platform(state: DevOpsAgentState) -> dict:
    analysis = state.get("analysis", {})
    return {
        "ci_platform": analysis.get("ci_platform", "github_actions"),
        "deployment_target": analysis.get("deployment_target", "eks"),
        "status": "platform_detected",
        "steps": _append_step(state, "detect_platform"),
    }


def generate_pipeline(state: DevOpsAgentState) -> dict:
    return {
        "pipeline_yaml": llm_service.generate_pipeline(
            analysis=state.get("analysis", {}),
            objective=state.get("objective", ""),
        ),
        "status": "pipeline_generated",
        "steps": _append_step(state, "generate_pipeline"),
    }


def generate_dockerfile(state: DevOpsAgentState) -> dict:
    return {
        "dockerfile": llm_service.generate_dockerfile(
            analysis=state.get("analysis", {}),
            objective=state.get("objective", ""),
        ),
        "status": "dockerfile_generated",
        "steps": _append_step(state, "generate_dockerfile"),
    }


def generate_kubernetes_manifests(state: DevOpsAgentState) -> dict:
    return {
        "deployment_yaml": llm_service.generate_kubernetes_manifests(
            analysis=state.get("analysis", {}),
            objective=state.get("objective", ""),
        ),
        "status": "kubernetes_manifests_generated",
        "steps": _append_step(state, "generate_kubernetes_manifests"),
    }


def security_review(state: DevOpsAgentState) -> dict:
    return {
        "security_notes": llm_service.security_review(
            objective=state.get("objective", ""),
            pipeline_yaml=state.get("pipeline_yaml", ""),
            dockerfile=state.get("dockerfile", ""),
            deployment_yaml=state.get("deployment_yaml", ""),
        ),
        "status": "security_reviewed",
        "steps": _append_step(state, "security_review"),
    }


def validate_output(state: DevOpsAgentState) -> dict:
    validation_errors = []
    pipeline_yaml = state.get("pipeline_yaml", "")
    dockerfile = state.get("dockerfile", "")
    deployment_yaml = state.get("deployment_yaml", "")

    if "name:" not in pipeline_yaml:
        validation_errors.append("Pipeline YAML must contain 'name:'.")
    if "jobs:" not in pipeline_yaml:
        validation_errors.append("Pipeline YAML must contain 'jobs:'.")
    if "FROM" not in dockerfile:
        validation_errors.append("Dockerfile must contain 'FROM'.")
    if "apiVersion" not in deployment_yaml:
        validation_errors.append("Kubernetes deployment YAML must contain 'apiVersion'.")

    result = {
        "project_type": state.get("project_type", ""),
        "ci_platform": state.get("ci_platform", ""),
        "deployment_target": state.get("deployment_target", ""),
        "pipeline_yaml": pipeline_yaml,
        "dockerfile": dockerfile,
        "deployment_yaml": deployment_yaml,
        "security_notes": state.get("security_notes", []),
        "validation_errors": validation_errors,
    }
    return {
        "result": result,
        "validation_errors": validation_errors,
        "status": "completed",
        "steps": _append_step(state, "validate_output"),
    }


def build_graph():
    builder = StateGraph(DevOpsAgentState)
    builder.add_node("analyze_request", analyze_request)
    builder.add_node("detect_platform", detect_platform)
    builder.add_node("generate_pipeline", generate_pipeline)
    builder.add_node("generate_dockerfile", generate_dockerfile)
    builder.add_node("generate_kubernetes_manifests", generate_kubernetes_manifests)
    builder.add_node("security_review", security_review)
    builder.add_node("validate_output", validate_output)

    builder.add_edge(START, "analyze_request")
    builder.add_edge("analyze_request", "detect_platform")
    builder.add_edge("detect_platform", "generate_pipeline")
    builder.add_edge("generate_pipeline", "generate_dockerfile")
    builder.add_edge("generate_dockerfile", "generate_kubernetes_manifests")
    builder.add_edge("generate_kubernetes_manifests", "security_review")
    builder.add_edge("security_review", "validate_output")
    builder.add_edge("validate_output", END)
    return builder.compile()


graph = build_graph()


def run_devops_agent(initial_state: DevOpsAgentState) -> DevOpsAgentState:
    return graph.invoke(initial_state)
