"""Prompt builders for Groq-powered DevOps artifact generation."""
import json
from typing import Any


def _context_block(context: dict[str, Any]) -> str:
    return json.dumps(context or {}, indent=2, sort_keys=True)


def analyze_request_messages(objective: str, context: dict[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Extract deployment intent from a DevOps request. Return a JSON "
                "object with exactly these keys: project_type, ci_platform, "
                "deployment_target. Use lowercase snake_case values. If a value "
                "is not explicit, infer the most likely value from the request."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Request:\n{objective}\n\n"
                f"Additional context JSON:\n{_context_block(context)}"
            ),
        },
    ]


def pipeline_messages(analysis: dict[str, Any], objective: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Generate only a GitHub Actions workflow YAML document. Do not wrap "
                "the answer in Markdown fences. The workflow must install "
                "dependencies, run tests, build a Docker image, run a Trivy security "
                "scan, push the image, and deploy to EKS. Use placeholders for "
                "secrets and account-specific values."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Project type: {analysis.get('project_type', 'fastapi')}\n"
                f"CI platform: {analysis.get('ci_platform', 'github_actions')}\n"
                f"Deployment target: {analysis.get('deployment_target', 'eks')}\n"
                f"Original request: {objective}"
            ),
        },
    ]


def dockerfile_messages(analysis: dict[str, Any], objective: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Generate only a production-ready Dockerfile. Do not wrap the answer "
                "in Markdown fences. Use Python 3.12, keep the image size minimal, "
                "avoid hardcoded secrets, and follow safe container defaults."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Project type: {analysis.get('project_type', 'fastapi')}\n"
                f"Deployment target: {analysis.get('deployment_target', 'eks')}\n"
                f"Original request: {objective}"
            ),
        },
    ]


def kubernetes_messages(analysis: dict[str, Any], objective: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Generate only a Kubernetes Deployment YAML document. Do not wrap "
                "the answer in Markdown fences. Include a Deployment resource, 2 "
                "replicas, readiness probe, liveness probe, and environment variable "
                "support. Use placeholders for image names and environment values."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Project type: {analysis.get('project_type', 'fastapi')}\n"
                f"Deployment target: {analysis.get('deployment_target', 'eks')}\n"
                f"Original request: {objective}"
            ),
        },
    ]


def security_review_messages(
    objective: str,
    pipeline_yaml: str,
    dockerfile: str,
    deployment_yaml: str,
) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Review generated deployment artifacts for security risks. Return "
                "only a valid JSON object with exactly one key: security_notes. "
                "security_notes must be an array of concise, actionable strings. "
                "Cover CI/CD security, container hardening, Kubernetes security, "
                "secret management, and IAM or cloud security recommendations. "
                "Do not wrap the JSON in Markdown fences."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Original request:\n{objective}\n\n"
                f"GitHub Actions workflow YAML:\n{pipeline_yaml}\n\n"
                f"Dockerfile:\n{dockerfile}\n\n"
                f"Kubernetes deployment YAML:\n{deployment_yaml}"
            ),
        },
    ]
