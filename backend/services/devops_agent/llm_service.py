"""Groq-backed helpers for the devops_agent graph."""
import json
import re
from typing import Any

from common import groq_clients as groq

from . import prompts


DEFAULT_ANALYSIS = {
    "project_type": "fastapi",
    "ci_platform": "github_actions",
    "deployment_target": "eks",
}


def _safe_json(raw: str, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return fallback
    return parsed if isinstance(parsed, dict) else fallback


def _normalize_token(value: Any, fallback: str) -> str:
    if not isinstance(value, str) or not value.strip():
        return fallback
    token = value.strip().lower().replace("-", "_").replace(" ", "_")
    return re.sub(r"[^a-z0-9_]", "", token) or fallback


def _strip_code_fence(text: str) -> str:
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def analyze_request(objective: str, context: dict[str, Any]) -> dict[str, str]:
    raw = groq.chat(prompts.analyze_request_messages(objective, context), json_mode=True)
    parsed = _safe_json(raw, DEFAULT_ANALYSIS)
    return {
        "project_type": _normalize_token(
            parsed.get("project_type"),
            DEFAULT_ANALYSIS["project_type"],
        ),
        "ci_platform": _normalize_token(
            parsed.get("ci_platform"),
            DEFAULT_ANALYSIS["ci_platform"],
        ),
        "deployment_target": _normalize_token(
            parsed.get("deployment_target"),
            DEFAULT_ANALYSIS["deployment_target"],
        ),
    }


def generate_pipeline(analysis: dict[str, Any], objective: str) -> str:
    return _strip_code_fence(groq.chat(prompts.pipeline_messages(analysis, objective)))


def generate_dockerfile(analysis: dict[str, Any], objective: str) -> str:
    return _strip_code_fence(groq.chat(prompts.dockerfile_messages(analysis, objective)))


def generate_kubernetes_manifests(analysis: dict[str, Any], objective: str) -> str:
    return _strip_code_fence(groq.chat(prompts.kubernetes_messages(analysis, objective)))


def security_review(
    objective: str,
    pipeline_yaml: str,
    dockerfile: str,
    deployment_yaml: str,
) -> list[str]:
    raw = groq.chat(
        prompts.security_review_messages(
            objective=objective,
            pipeline_yaml=pipeline_yaml,
            dockerfile=dockerfile,
            deployment_yaml=deployment_yaml,
        ),
        json_mode=True,
    )
    parsed = _safe_json(raw, {"security_notes": []})
    notes = parsed.get("security_notes", [])
    if not isinstance(notes, list):
        return []
    return [note for note in notes if isinstance(note, str) and note.strip()]
