"""Routes requests to the FDA/FDE agents and runs joint engagements."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field

from .agents import FDA, FDE, PROFILES, Agent, AgentReply
from .config import Settings
from .knowledge import KnowledgeBase
from .llm import LLM, Message, build_llm

_FDA_TERMS = {
    "architecture": 3, "architect": 3, "design": 2, "strategy": 3, "roadmap": 3, "vendor": 2,
    "compare": 2, "comparison": 2, "choose": 2, "select": 1, "selection": 2, "tco": 3, "roi": 3,
    "cost": 1, "budget": 2, "governance": 3, "compliance": 3, "regulation": 3, "risk": 2,
    "build vs buy": 3, "requirements": 2, "stakeholder": 3, "platform": 1, "reference": 1,
    "scalability": 2, "nfr": 3, "adr": 3, "trade-off": 2, "tradeoff": 2, "business": 2,
    "use case": 2, "use-case": 2, "discovery": 3, "should we": 2, "which": 1, "policy": 2,
    "ai act": 3, "hipaa": 2, "gdpr": 2, "enterprise": 1, "target state": 3, "options": 1,
}
_FDE_TERMS = {
    "code": 3, "implement": 3, "implementation": 3, "python": 3, "typescript": 3, "deploy": 2,
    "debug": 3, "error": 3, "exception": 3, "traceback": 3, "bug": 3, "fix": 2, "api": 1,
    "script": 3, "docker": 3, "kubernetes": 3, "k8s": 3, "terraform": 3, "pipeline": 1,
    "fine-tune": 2, "finetune": 2, "train": 1, "endpoint": 2, "sdk": 2, "function": 1,
    "integrate": 2, "test": 1, "unit test": 3, "notebook": 2, "write": 1, "sql": 2, "langchain": 2,
    "langgraph": 2, "llamaindex": 2, "vllm": 2, "pytorch": 3, "install": 2, "snippet": 3,
    "example": 1, "how do i": 2, "how to": 1, "ci/cd": 2, "build": 1, "configure": 2,
}


def _score(text: str, terms: dict[str, int]) -> int:
    total = 0
    for term, weight in terms.items():
        pattern = r"\b" + re.escape(term) + r"\b"
        total += weight * len(re.findall(pattern, text))
    return total


def route(message: str) -> str:
    """Return "fda", "fde" or "both" for a free-form request."""
    text = message.lower()
    fda, fde = _score(text, _FDA_TERMS), _score(text, _FDE_TERMS)
    if fda == 0 and fde == 0:
        return "fda"
    if fda and fde and min(fda, fde) / max(fda, fde) >= 0.75:
        return "both"
    return "fda" if fda > fde else "fde"


@dataclass
class Session:
    id: str
    transcript: list[dict] = field(default_factory=list)

    def last_user_message(self) -> str:
        return next((t["content"] for t in reversed(self.transcript) if t["role"] == "user"), "")

    def history_for(self, agent_id: str, limit: int = 12) -> list[Message]:
        msgs: list[Message] = []
        for t in self.transcript[-limit:]:
            if t["role"] == "user":
                msgs.append({"role": "user", "content": t["content"]})
            elif t["agent"] == agent_id:
                msgs.append({"role": "assistant", "content": t["content"]})
            else:
                msgs.append({"role": "user", "content": f"[{t['name']} said]:\n{t['content']}"})
        merged: list[Message] = []
        for m in msgs:
            if merged and merged[-1]["role"] == m["role"]:
                merged[-1] = {"role": m["role"], "content": merged[-1]["content"] + "\n\n" + m["content"]}
            else:
                merged.append(m)
        while merged and merged[0]["role"] != "user":
            merged.pop(0)
        return merged


class Orchestrator:
    def __init__(self, settings: Settings | None = None, llm: LLM | None = None,
                 kb: KnowledgeBase | None = None):
        self.settings = settings or Settings()
        self.kb = kb or KnowledgeBase.from_dir(self.settings.knowledge_dir)
        self.llm = llm or build_llm(self.settings)
        self.agents = {
            pid: Agent(profile, self.kb, self.llm, self.settings.top_k)
            for pid, profile in PROFILES.items()
        }
        self.sessions: dict[str, Session] = {}

    def session(self, session_id: str | None) -> Session:
        if session_id and session_id in self.sessions:
            return self.sessions[session_id]
        s = Session(id=uuid.uuid4().hex)
        self.sessions[s.id] = s
        return s

    def _record(self, session: Session, reply: AgentReply) -> None:
        session.transcript.append(
            {"role": "assistant", "agent": reply.agent, "name": reply.name, "content": reply.content}
        )

    def chat(self, message: str, agent: str = "auto", session_id: str | None = None) -> dict:
        session = self.session(session_id)
        target = route(message) if agent == "auto" else agent
        if target not in ("fda", "fde", "both"):
            raise ValueError(f"Unknown agent: {agent}")
        ids = ["fda", "fde"] if target == "both" else [target]

        histories = {i: session.history_for(i) for i in ids}
        previous_request = session.last_user_message()
        session.transcript.append({"role": "user", "content": message})
        replies: list[AgentReply] = []
        for i in ids:
            extra = ""
            if replies:
                extra = f"[{replies[-1].name} already answered]:\n{replies[-1].content}"
            task = "Add the implementation perspective; do not repeat the architect." if extra else ""
            reply = self.agents[i].respond(
                message, histories[i], extra_context=extra, task=task,
                previous_request=previous_request,
            )
            self._record(session, reply)
            replies.append(reply)
        return {"session_id": session.id, "routed_to": target,
                "replies": [r.to_dict() for r in replies]}

    def engagement(self, brief: str, session_id: str | None = None, review: bool = True) -> dict:
        """FDA designs the solution, FDE plans and builds it, FDA reviews the build."""
        session = self.session(session_id)
        fda_history, fde_history = session.history_for(FDA.id), session.history_for(FDE.id)
        previous_request = session.last_user_message()
        session.transcript.append({"role": "user", "content": brief})
        fda, fde = self.agents[FDA.id], self.agents[FDE.id]

        design = fda.respond(
            brief,
            fda_history,
            previous_request=previous_request,
            task="Run discovery and produce the target solution architecture and roadmap for this "
                 "customer brief, ending with explicit handoff notes for the AI FDE.",
        )
        self._record(session, design)

        build = fde.respond(
            brief,
            fde_history,
            previous_request=previous_request,
            extra_context=f"[AI FDA solution design]:\n{design.content}",
            task="Implement the AI FDA's design: give the build plan, project structure, key "
                 "runnable code, evaluation plan and deployment steps. Flag any design concerns.",
        )
        self._record(session, build)
        steps = [design, build]

        if review:
            critique = fda.respond(
                brief,
                extra_context=f"[AI FDA design]:\n{design.content}\n\n[AI FDE build]:\n{build.content}",
                task="Review the AI FDE's build against your design: confirm alignment, call out "
                     "gaps or risks, and give a go/no-go with the top 3 follow-ups. Be brief.",
            )
            self._record(session, critique)
            steps.append(critique)

        return {"session_id": session.id, "steps": [s.to_dict() for s in steps]}
