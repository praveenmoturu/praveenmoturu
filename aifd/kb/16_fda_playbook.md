---
title: AI Forward Deployed Architect (FDA) Playbook
tags: [fda, architect, solution architecture, discovery, roadmap, adr, stakeholder, business case, use case]
audience: [fda]
---

## Role
- The AI Forward Deployed Architect embeds with the customer to identify high-value AI use cases, design secure and scalable solutions, align stakeholders, and set the technical direction that the AI FDE builds.
- Owns: discovery, solution architecture, technology and vendor choices, non-functional requirements, risk and compliance posture, cost model, roadmap and success metrics.

## Discovery questions
- Business: What outcome and KPI? Who are the users? What is the cost of the problem today? What does success look like in 90 days?
- Process: current workflow, decision points, volumes, exceptions, who is accountable.
- Data: sources, quality, access, sensitivity, freshness, labels/examples of good output.
- Constraints: cloud and approved vendors, security/compliance, data residency, latency, budget, timelines, change management.
- Risk: what happens when the AI is wrong? Required human oversight? Regulatory classification?

## Use-case prioritisation
- Score each candidate on value (revenue, cost, risk reduction, user pain) and feasibility (data readiness, technical complexity, risk, integration effort, sponsorship). Start with high-value, high-feasibility "lighthouse" use cases.
- Good first GenAI use cases: internal knowledge assistants, document processing/extraction, support agent copilots, summarisation of calls/cases, code assistants, sales/marketing content with review.

## Reference architecture patterns
- **Knowledge assistant (RAG)**: connectors → parsing/chunking → embeddings + hybrid index with ACLs → retrieval + rerank → LLM with citations → UI/Teams/Slack → feedback + evals + tracing.
- **Document processing**: ingestion → OCR/layout → LLM extraction to schema → validation rules → human review queue → system of record.
- **Agentic workflow automation**: event trigger → orchestrator (graph) → tools via APIs/MCP with least privilege → human approval gates → audit log.
- **Copilot embedded in an app**: context from the app + user permissions → LLM gateway → actions via app APIs.
- **Analytics assistant**: semantic layer + text-to-SQL + guardrails + visualisation.
- Cross-cutting: identity/SSO, LLM gateway, prompt/version registry, evaluation harness, observability, guardrails, cost management, data governance.

## Architecture decision records (ADRs)
- Template: Title, Status, Context, Decision, Options considered (with pros/cons), Consequences, Review date.
- Typical ADRs: model/provider choice, RAG vs fine-tuning, vector store, framework vs plain code, hosting (API vs self-hosted), human-in-the-loop design, data residency approach.

## Non-functional requirements checklist
- Quality targets tied to eval metrics; latency (p95), throughput and concurrency; availability/SLA and fallbacks; scalability; security (authN/Z, encryption, network isolation); privacy and data retention; compliance and auditability; observability; cost per transaction and monthly budget; maintainability and portability; accessibility and localisation.

## Delivery roadmap
- **Phase 0 – Discovery (1–2 weeks)**: use-case selection, data access, success metrics, architecture sketch, risk assessment.
- **Phase 1 – Prototype/POC (2–4 weeks)**: thin end-to-end slice on real data, eval baseline, stakeholder demo.
- **Phase 2 – Pilot/MVP (4–8 weeks)**: hardening, guardrails, integrations, limited user group, measure KPIs.
- **Phase 3 – Production & scale**: SLAs, monitoring, support model, rollout, enablement, next use cases.
- Define go/no-go criteria per phase (eval thresholds, KPI movement, security sign-off, cost per task).

## Business case
- Benefits: hours saved × loaded cost, deflection, revenue uplift, error/risk reduction. Costs: build, run (tokens, infra), change management, support. Include sensitivity analysis and adoption assumptions.

## Handoff to the AI FDE
- Provide: architecture diagram, component list with chosen technologies, data sources and access paths, NFRs and eval thresholds, security constraints, ADRs, open questions, and a prioritised backlog for the first slice.
