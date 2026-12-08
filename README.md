# AI FDA & AI FDE

A multi-agent app with two LLM-powered AI specialists that share a curated knowledge base covering the whole AI field:

| Agent | Role | Owns |
|---|---|---|
| **AI FDA** — AI Forward Deployed Architect | Turns business problems into feasible, secure, cost-effective AI designs | Discovery, use-case prioritisation, reference architectures, model/vendor/cloud selection, NFRs, governance & compliance, cost models, ADRs, roadmaps |
| **AI FDE** — AI Forward Deployed Engineer | Builds and ships production AI in the customer's stack | Code, integrations, RAG/agents/fine-tuning implementation, evals, serving, LLMOps, debugging, deployment, runbooks |

## How it works

```mermaid
flowchart LR
  U[User / customer brief] --> O{Orchestrator}
  O -- auto-route --> FDA[AI FDA agent]
  O -- auto-route --> FDE[AI FDE agent]
  O -- engagement --> E1[1. FDA designs] --> E2[2. FDE builds] --> E3[3. FDA reviews]
  FDA & FDE --> KB[(AI knowledge base<br/>BM25 retrieval)]
  FDA & FDE --> LLM[[Anthropic / OpenAI-compatible LLM<br/>or offline mode]]
```

- **Knowledge base** (`aifd/kb/*.md`, shipped with the package): 17 topics — AI/ML foundations, LLM landscape & model selection, prompt/context engineering, RAG, agents & MCP, fine-tuning, evaluation, LLMOps/MLOps, infrastructure & cost, security & guardrails, governance & regulation, classical ML, vision/speech/multimodal, cloud AI platforms, data engineering, plus FDA and FDE playbooks. Add or edit Markdown files to extend it; each agent retrieves relevant sections and cites them as `[n]`.
- **Agents** (`aifd/agents.py`): role-specific system prompts, expertise, response structure and checklists. Retrieval is boosted toward each agent's audience.
- **Orchestrator** (`aifd/orchestrator.py`): auto-routes a message to the FDA, FDE or both; keeps per-session shared transcripts so the agents see each other's answers; runs a full **engagement** (FDA design → FDE implementation → FDA review).
- **Providers** (`aifd/llm.py`): Anthropic, any OpenAI-compatible endpoint (OpenAI, Azure OpenAI, vLLM, Ollama, Groq, Together…), or **offline** mode, which answers extractively from the knowledge base when no API key is set.

## Quick start

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env   # optional: add ANTHROPIC_API_KEY or OPENAI_API_KEY, then `set -a; . ./.env; set +a`

aifd serve                     # web UI at http://127.0.0.1:8000
aifd ask "Should we use RAG or fine-tuning for a support copilot?"
aifd ask --agent fde "Write a FastAPI endpoint that streams Claude responses"
aifd engage "A hospital wants a HIPAA-compliant assistant over internal clinical policies"
aifd chat                      # interactive; prefix lines with /fda, /fde or /both
aifd search "prompt injection"
```

Docker:

```bash
docker build -t aifd . && docker run -p 8000:8000 -e ANTHROPIC_API_KEY=... aifd
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `AIFD_PROVIDER` | `auto` | `auto` picks Anthropic, then OpenAI, then offline |
| `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL` | — / `claude-sonnet-4-20250514` | Anthropic |
| `OPENAI_API_KEY` / `OPENAI_MODEL` / `OPENAI_BASE_URL` | — / `gpt-4o-mini` / OpenAI | OpenAI or compatible |
| `AIFD_TOP_K` | `6` | Knowledge chunks retrieved per answer |
| `AIFD_TEMPERATURE` / `AIFD_MAX_TOKENS` | `0.3` / `2500` | Generation settings |
| `AIFD_KNOWLEDGE_DIR` | `aifd/kb` | Knowledge base location |

## API

| Method & path | Body / params | Description |
|---|---|---|
| `POST /api/chat` | `{message, agent: auto\|fda\|fde\|both, session_id?}` | Ask one or both agents |
| `POST /api/engagement` | `{brief, session_id?, review?}` | FDA design → FDE build → FDA review |
| `GET /api/agents` | | Agent profiles and active provider |
| `GET /api/route?q=` | | Which agent a message would go to |
| `GET /api/knowledge/search?q=&k=` | | Search the knowledge base |
| `GET /api/knowledge/topics` | | List topics |
| `GET /api/sessions/{id}` | | Session transcript |

## Tests

```bash
pytest -q
```
