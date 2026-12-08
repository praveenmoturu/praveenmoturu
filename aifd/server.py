"""FastAPI server exposing the FDA/FDE agents and a web UI."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__
from .agents import PROFILES
from .orchestrator import Orchestrator, route

STATIC_DIR = Path(__file__).resolve().parent / "static"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    agent: Literal["auto", "fda", "fde", "both"] = "auto"
    session_id: str | None = None


class EngagementRequest(BaseModel):
    brief: str = Field(min_length=1)
    session_id: str | None = None
    review: bool = True


def create_app(orchestrator: Orchestrator | None = None) -> FastAPI:
    orch = orchestrator or Orchestrator()
    app = FastAPI(title="AI FDA & AI FDE", version=__version__)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "provider": orch.llm.name, "chunks": len(orch.kb.chunks)}

    @app.get("/api/agents")
    def agents() -> dict:
        return {
            "provider": orch.llm.name,
            "agents": [
                {"id": p.id, "name": p.name, "title": p.title, "mission": p.mission,
                 "expertise": list(p.expertise)}
                for p in PROFILES.values()
            ],
        }

    @app.post("/api/chat")
    def chat(req: ChatRequest) -> dict:
        return orch.chat(req.message, agent=req.agent, session_id=req.session_id)

    @app.post("/api/engagement")
    def engagement(req: EngagementRequest) -> dict:
        return orch.engagement(req.brief, session_id=req.session_id, review=req.review)

    @app.get("/api/route")
    def route_message(q: str) -> dict:
        return {"routed_to": route(q)}

    @app.get("/api/knowledge/topics")
    def topics() -> dict:
        return {"topics": orch.kb.topics}

    @app.get("/api/knowledge/search")
    def search(q: str, k: int = 5) -> dict:
        return {
            "results": [
                {"citation": r.chunk.citation(), "score": round(r.score, 3), "text": r.chunk.text}
                for r in orch.kb.search(q, top_k=k)
            ]
        }

    @app.get("/api/sessions/{session_id}")
    def get_session(session_id: str) -> dict:
        s = orch.sessions.get(session_id)
        if not s:
            raise HTTPException(404, "session not found")
        return {"session_id": s.id, "transcript": s.transcript}

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    return app


app = create_app()
