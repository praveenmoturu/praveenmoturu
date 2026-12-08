from fastapi.testclient import TestClient

from aifd.config import Settings
from aifd.knowledge import KnowledgeBase, parse_markdown, tokenize
from aifd.llm import OfflineLLM
from aifd.orchestrator import Orchestrator, route
from aifd.server import create_app


class FakeLLM:
    name = "fake"

    def __init__(self):
        self.calls = []

    def complete(self, system, messages):
        self.calls.append((system, messages))
        return f"reply #{len(self.calls)}"


def kb():
    return KnowledgeBase.from_dir(Settings().knowledge_dir)


def test_parse_markdown_front_matter_and_sections():
    raw = "---\ntitle: T\ntags: [a, b]\naudience: [fde]\n---\nintro\n## S1\nalpha\n## S2\nbeta\n"
    chunks = parse_markdown(raw, "doc")
    assert [c.section for c in chunks] == ["", "S1", "S2"]
    assert chunks[1].doc_title == "T" and chunks[1].tags == ["a", "b"]
    assert chunks[1].audience == ["fde"]


def test_tokenize_splits_hyphenated_words():
    assert {"hipaa-compliant", "hipaa", "compliant"} <= set(tokenize("HIPAA-compliant assistant"))


def test_knowledge_base_covers_core_ai_topics():
    base = kb()
    assert len(base.chunks) > 80
    for query, expected in [
        ("prompt injection defences", "Security"),
        ("chunking strategies for retrieval", "Retrieval-Augmented"),
        ("LoRA QLoRA fine-tuning", "Fine-Tuning"),
        ("EU AI Act high-risk obligations", "Governance"),
        ("vLLM continuous batching serving", "LLMOps"),
    ]:
        top = base.search(query, top_k=3)
        assert any(expected in r.chunk.doc_title for r in top), query


def test_routing():
    assert route("Design the target architecture and roadmap for our AI strategy") == "fda"
    assert route("Write Python code to fix this traceback in my Docker deploy") == "fde"
    assert route("hello") == "fda"


def test_chat_uses_llm_with_grounding_and_keeps_session():
    llm = FakeLLM()
    orch = Orchestrator(llm=llm, kb=kb())
    first = orch.chat("Compare RAG vs fine-tuning cost and risk", agent="fda")
    assert first["replies"][0]["content"] == "reply #1"
    system, messages = llm.calls[0]
    assert "AI Forward Deployed Architect" in system and "KNOWLEDGE CONTEXT" in system
    assert first["replies"][0]["sources"]

    orch.chat("Now implement it", agent="fde", session_id=first["session_id"])
    _, messages = llm.calls[1]
    assert "AI Forward Deployed Engineer" in llm.calls[1][0]
    assert "[AI FDA said]" in messages[0]["content"]


def test_retrieval_uses_request_not_generic_task():
    base = kb()
    agent = Orchestrator(llm=OfflineLLM(), kb=base).agents["fda"]
    reply = agent.respond("QLoRA fine-tuning of Llama for claims", task="Produce the architecture and roadmap")
    assert any("Fine-Tuning" in s["citation"] for s in reply.sources)


def test_follow_up_retrieval_uses_previous_question():
    agent = Orchestrator(llm=OfflineLLM(), kb=kb()).agents["fde"]
    reply = agent.respond("Can you expand on that?",
                          previous_request="How do I serve models with vLLM?")
    assert any("LLMOps" in s["citation"] for s in reply.sources)


def test_new_topic_is_not_crowded_out_by_previous_request():
    orch = Orchestrator(llm=OfflineLLM(), kb=kb())
    first = orch.chat("How do I serve models with vLLM continuous batching quantization?", agent="fde")
    second = orch.chat("What does the EU AI Act require for high-risk systems?", agent="fde",
                       session_id=first["session_id"])
    citations = [s["citation"] for s in second["replies"][0]["sources"]]
    assert "Governance" in citations[0] and not any("LLMOps" in c for c in citations)


def test_engagement_follow_up_keeps_previous_topic():
    orch = Orchestrator(llm=OfflineLLM(), kb=kb())
    first = orch.engagement("Serve Llama with vLLM continuous batching", review=False)
    second = orch.engagement("Can you expand on that?", session_id=first["session_id"], review=False)
    for step in second["steps"]:
        assert any("LLMOps" in s["citation"] for s in step["sources"])


def test_engagement_runs_design_build_review():
    llm = FakeLLM()
    orch = Orchestrator(llm=llm, kb=kb())
    result = orch.engagement("Bank wants a call-centre copilot")
    assert [s["agent"] for s in result["steps"]] == ["fda", "fde", "fda"]
    assert "reply #1" in llm.calls[1][1][-1]["content"]

    orch.engagement("Now for the claims team", session_id=result["session_id"], review=False)
    assert "call-centre copilot" in llm.calls[3][1][0]["content"]


def test_offline_mode_answers_from_knowledge():
    orch = Orchestrator(llm=OfflineLLM(), kb=kb())
    reply = orch.chat("How do I evaluate a RAG system?", agent="fde")["replies"][0]
    assert "offline mode" in reply["content"] and "Relevant guidance" in reply["content"]


def test_api_endpoints():
    client = TestClient(create_app(Orchestrator(llm=FakeLLM(), kb=kb())))
    assert client.get("/health").json()["status"] == "ok"
    assert {a["id"] for a in client.get("/api/agents").json()["agents"]} == {"fda", "fde"}
    r = client.post("/api/chat", json={"message": "Write Python code for embeddings", "agent": "auto"})
    assert r.json()["routed_to"] == "fde"
    r = client.post("/api/engagement", json={"brief": "Insurer claims triage", "review": False})
    assert len(r.json()["steps"]) == 2
    assert client.get("/api/knowledge/search", params={"q": "vector database"}).json()["results"]
    assert client.get("/").status_code == 200
    r = client.post("/api/chat", json={"message": "hi", "session_id": "guessable"})
    assert r.json()["session_id"] != "guessable"
    assert client.get("/api/sessions/guessable").status_code == 404
