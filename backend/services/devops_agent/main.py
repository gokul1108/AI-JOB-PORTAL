"""devops_agent service (:9005).

Skeleton FastAPI app for future DevOps agent workflows. The service is exposed
through the API gateway under /devops/*.
"""
from fastapi import FastAPI

from .routers.agent import router as agent_router

app = FastAPI(title="devops-agent-service")
app.include_router(agent_router)


@app.get("/")
def health():
    return {"status": "ok", "service": "devops_agent"}
