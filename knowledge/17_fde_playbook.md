---
title: AI Forward Deployed Engineer (FDE) Playbook
tags: [fde, engineer, implementation, delivery, prototype, production, integration, debugging, code]
audience: [fde]
---

## Role
- The AI Forward Deployed Engineer works on-site (or embedded) with the customer to ship working AI systems fast: prototypes in days, production in weeks. Part software engineer, part ML engineer, part consultant.
- Owns: environment setup, integrations, implementation, evals, deployment, performance and cost tuning, debugging in the customer's stack, documentation and handover.

## Engagement workflow
1. **Get access early**: repos, cloud accounts, data samples, API keys, VPN, model endpoints — access is usually the critical path.
2. **Thin slice end to end**: ingest a small real dataset → minimal pipeline → simple UI or API → demo within the first week.
3. **Eval harness**: golden set + automated scoring in CI before optimising.
4. **Iterate**: error analysis → fix the biggest failure category → re-run evals.
5. **Harden**: auth, guardrails, retries, observability, cost controls, load testing.
6. **Deploy**: containerise, IaC, CI/CD, staging → canary → production.
7. **Handover**: runbook, architecture docs, dashboards, training sessions, backlog.

## Reference project layout (Python)
```
app/
  api.py          # FastAPI endpoints
  config.py       # pydantic-settings, env vars
  llm.py          # provider client with retries, timeouts, tracing
  retrieval.py    # ingestion, chunking, embeddings, search
  agents/         # tools, graphs, prompts
  prompts/        # versioned prompt templates
evals/
  dataset.jsonl   # golden set
  run_evals.py    # scoring + thresholds (fails CI on regression)
tests/
infra/            # Terraform / Bicep / Helm
Dockerfile
pyproject.toml
```

## Implementation snippets
- Robust LLM call: set timeouts, retry on 429/5xx with exponential backoff and jitter (tenacity), stream where UX needs it, log tokens/cost/latency with a trace ID.
- Structured output: define a Pydantic model, request JSON schema / tool call, validate, retry once with the validation error.
- Hybrid retrieval: run BM25 and vector search in parallel, fuse with reciprocal rank fusion (score = Σ 1/(60 + rank)), rerank the top 50 with a cross-encoder, keep the top 5 with citations.
- Tool definitions: small, single-purpose, typed, idempotent; return concise, model-friendly results and actionable errors.

## Debugging LLM systems
- Look at traces first: what exactly was in the prompt and context?
- Classify failures: retrieval miss, prompt ambiguity, model capability, tool error, data quality, parsing.
- Reproduce with a fixed seed/temperature 0 and add the case to the eval set.
- Common issues: rate limits (backoff, quota increase, batching), context overflow (trim/summarise), JSON parse errors (structured outputs), latency spikes (streaming, smaller model, caching), embedding/index mismatch after model change.

## Working with customers
- Over-communicate: daily progress, weekly demos, visible blockers.
- Build with the customer's engineers to transfer ownership; follow their conventions and security processes.
- Capture field feedback and reusable components to productise across engagements.
