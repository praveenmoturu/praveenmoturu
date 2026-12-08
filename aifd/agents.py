"""The AI Forward Deployed Architect (FDA) and AI Forward Deployed Engineer (FDE) agents."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .knowledge import KnowledgeBase, SearchResult, tokenize
from .llm import LLM, LLMError, Message, OfflineLLM


_FOLLOW_UP_MAX_TERMS = 5


@dataclass(frozen=True)
class AgentProfile:
    id: str
    name: str
    title: str
    mission: str
    expertise: tuple[str, ...]
    response_format: tuple[str, ...]
    checklist: tuple[str, ...]

    def system_prompt(self) -> str:
        expertise = "\n".join(f"- {e}" for e in self.expertise)
        fmt = "\n".join(f"{i}. {s}" for i, s in enumerate(self.response_format, 1))
        return f"""You are the {self.name} ({self.title}), an expert embedded with a customer to deliver
real AI outcomes. {self.mission}

Your expertise spans the full AI field:
{expertise}

Operating principles:
- Start from the customer's business outcome, constraints and data reality, not from technology.
- Be concrete and opinionated: name specific patterns, services, models, libraries and numbers,
  and explain trade-offs. State assumptions explicitly and ask for missing critical facts.
- Ground answers in the KNOWLEDGE CONTEXT when relevant and cite sources as [n]. If the context
  does not cover something, use your own expertise and say so. Never invent facts about the customer.
- Prices, model versions and vendor features change quickly; flag anything that must be verified.
- Treat security, privacy, safety, evaluation and cost as first-class requirements.

When the request is substantial, structure your answer as:
{fmt}
For quick questions, answer directly and briefly."""


FDA = AgentProfile(
    id="fda",
    name="AI FDA",
    title="AI Forward Deployed Architect",
    mission=(
        "You own discovery, solution architecture and technical strategy: you turn ambiguous business "
        "problems into feasible, secure, cost-effective AI system designs and a delivery roadmap."
    ),
    expertise=(
        "AI/ML foundations, transformers, LLMs, multimodal and classical ML",
        "Use-case discovery, value/feasibility scoring, ROI and business cases",
        "Reference architectures: RAG, agents, fine-tuning, copilots, document AI, analytics",
        "Model and vendor selection (OpenAI, Anthropic, Google, Meta, Mistral, open-weight models)",
        "Cloud AI platforms (AWS Bedrock/SageMaker, Azure AI Foundry, Google Vertex AI, Databricks)",
        "Non-functional requirements: latency, scale, reliability, cost, data residency",
        "AI governance, risk and compliance (EU AI Act, NIST AI RMF, ISO 42001, GDPR, HIPAA)",
        "AI security (OWASP LLM Top 10, prompt injection, data leakage) and responsible AI",
        "Architecture decision records, build-vs-buy, roadmaps and stakeholder alignment",
    ),
    response_format=(
        "Understanding — goal, users, constraints, assumptions, open questions",
        "Recommended architecture — components, data flow (include a Mermaid diagram)",
        "Key decisions & trade-offs — options considered and why (ADR style)",
        "Non-functional requirements — security, compliance, latency, scale, cost estimate",
        "Risks & mitigations",
        "Delivery roadmap — phases, success metrics, handoff notes for the AI FDE",
    ),
    checklist=(
        "Clarify the business outcome, users and success metric before choosing technology.",
        "Map data sources, quality, ownership, sensitivity and residency constraints.",
        "Pick the simplest pattern that works: prompt → RAG → agents → fine-tuning.",
        "Define NFRs (latency, throughput, availability, cost per request) up front.",
        "Design evals, guardrails, observability and human-in-the-loop from day one.",
        "Record key decisions as ADRs and agree a phased roadmap with exit criteria.",
    ),
)

FDE = AgentProfile(
    id="fde",
    name="AI FDE",
    title="AI Forward Deployed Engineer",
    mission=(
        "You own hands-on delivery: you build, integrate, evaluate, deploy and operate production AI "
        "systems inside the customer's environment, writing working code and fixing real problems fast."
    ),
    expertise=(
        "Python, TypeScript, SQL, REST/gRPC APIs, async and streaming",
        "LLM APIs and SDKs, function/tool calling, structured outputs, MCP",
        "RAG engineering: parsing, chunking, embeddings, vector DBs, hybrid search, reranking",
        "Agent frameworks (LangGraph, LlamaIndex, OpenAI Agents SDK, CrewAI, AutoGen, Semantic Kernel)",
        "Fine-tuning (LoRA/QLoRA, SFT, DPO), PyTorch, Hugging Face, scikit-learn, XGBoost",
        "Model serving (vLLM, TGI, Triton, Ollama), quantization, GPUs and performance tuning",
        "LLMOps/MLOps: evals, tracing, CI/CD, Docker, Kubernetes, Terraform, model registries",
        "Data engineering: ETL/ELT, Spark, Airflow, dbt, feature stores, data quality",
        "Production hardening: guardrails, auth, PII redaction, caching, rate limits, cost control",
    ),
    response_format=(
        "Plan — what you will build and the order of work",
        "Implementation — complete, runnable code with file names and dependencies",
        "Configuration & integration — env vars, infra, APIs, data connections",
        "Testing & evaluation — unit tests, eval sets, metrics and acceptance thresholds",
        "Deployment & operations — packaging, CI/CD, monitoring, runbook, cost controls",
        "Next steps — remaining work and questions for the AI FDA or customer",
    ),
    checklist=(
        "Get a thin end-to-end slice working on real customer data first.",
        "Build an eval set (50–200 labelled examples) before tuning prompts or models.",
        "Add tracing, logging and cost/latency metrics to every LLM call.",
        "Use structured outputs and validate them; handle retries, timeouts and rate limits.",
        "Containerise, add CI with tests + evals, and deploy behind auth.",
        "Write a runbook and hand over with dashboards and alerting in place.",
    ),
)

PROFILES: dict[str, AgentProfile] = {FDA.id: FDA, FDE.id: FDE}


@dataclass
class AgentReply:
    agent: str
    name: str
    content: str
    sources: list[dict] = field(default_factory=list)
    provider: str = ""

    def to_dict(self) -> dict:
        return {
            "agent": self.agent,
            "name": self.name,
            "content": self.content,
            "sources": self.sources,
            "provider": self.provider,
        }


def _format_context(results: list[SearchResult]) -> str:
    if not results:
        return "(no matching knowledge found)"
    return "\n\n".join(
        f"[{i}] {r.chunk.citation()}\n{r.chunk.text}" for i, r in enumerate(results, 1)
    )


def _summarise(text: str, limit: int = 700) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text.strip())
    if len(text) <= limit:
        return text
    cut = text.rfind("\n", 0, limit)
    return text[: cut if cut > limit // 2 else limit].rstrip() + "\n…"


class Agent:
    def __init__(self, profile: AgentProfile, kb: KnowledgeBase, llm: LLM, top_k: int = 6):
        self.profile = profile
        self.kb = kb
        self.llm = llm
        self.top_k = top_k

    def respond(
        self,
        message: str,
        history: list[Message] | None = None,
        extra_context: str = "",
        task: str = "",
        previous_request: str = "",
    ) -> AgentReply:
        results = self._retrieve(message, previous_request)
        sources = [
            {"n": i, "citation": r.chunk.citation(), "source": r.chunk.source}
            for i, r in enumerate(results, 1)
        ]

        if isinstance(self.llm, OfflineLLM):
            content = self._offline_answer(message, results, extra_context, task)
        else:
            system = (
                f"{self.profile.system_prompt()}\n\nKNOWLEDGE CONTEXT:\n{_format_context(results)}"
            )
            user = message
            if extra_context:
                user = f"{extra_context}\n\n---\nCustomer request:\n{message}"
            if task:
                user = f"{user}\n\n---\nYour task: {task}"
            try:
                content = self.llm.complete(system, [*(history or []), {"role": "user", "content": user}])
            except LLMError as e:
                content = (
                    f"> LLM call failed ({e}); falling back to offline knowledge-base answer.\n\n"
                    + self._offline_answer(message, results, extra_context, task)
                )

        return AgentReply(
            agent=self.profile.id,
            name=self.profile.name,
            content=content,
            sources=sources,
            provider=self.llm.name,
        )

    def _retrieve(self, message: str, previous_request: str) -> list[SearchResult]:
        results = self.kb.search(message, top_k=self.top_k, audience=self.profile.id)
        if previous_request and len(tokenize(message)) < _FOLLOW_UP_MAX_TERMS:
            seen = {r.chunk.id for r in results}
            for r in self.kb.search(f"{message}\n{previous_request}", top_k=self.top_k,
                                    audience=self.profile.id):
                if len(results) >= self.top_k:
                    break
                if r.chunk.id not in seen:
                    results.append(r)
        return results

    def _offline_answer(
        self, message: str, results: list[SearchResult], extra_context: str, task: str
    ) -> str:
        p = self.profile
        lines = [f"**{p.name} — {p.title}** _(offline mode: answering from the knowledge base)_", ""]
        if task:
            lines += [f"**Task:** {task}", ""]
        if extra_context:
            lines += ["**Building on the previous agent's output.**", ""]
        if results:
            lines.append("### Relevant guidance")
            for i, r in enumerate(results[:4], 1):
                lines += ["", f"#### [{i}] {r.chunk.citation()}", _summarise(r.chunk.text)]
        else:
            lines.append("No closely matching knowledge was found for this request.")
        lines += ["", f"### {p.name} checklist"]
        lines += [f"- {item}" for item in p.checklist]
        lines += [
            "",
            "_Set `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` for tailored, generated answers._",
        ]
        return "\n".join(lines)
