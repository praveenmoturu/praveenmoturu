---
title: AI Security, Safety and Guardrails
tags: [security, safety, prompt injection, guardrails, owasp, red teaming, pii, jailbreak, privacy]
audience: [fda, fde]
---

## OWASP Top 10 for LLM Applications (2025)
1. Prompt injection (direct and indirect via documents, web pages, emails, tool outputs).
2. Sensitive information disclosure (PII, secrets, proprietary data in outputs or logs).
3. Supply chain (compromised models, datasets, packages, plugins).
4. Data and model poisoning.
5. Improper output handling (XSS, SQL/command injection from model output).
6. Excessive agency (over-privileged tools, autonomous irreversible actions).
7. System prompt leakage.
8. Vector and embedding weaknesses (cross-tenant leakage, inversion, poisoning).
9. Misinformation (hallucination, overreliance).
10. Unbounded consumption (denial of wallet, resource exhaustion).

## Defences against prompt injection
- There is no complete fix; design assuming the model can be manipulated.
- Treat all external content as untrusted; delimit it and instruct the model to treat it as data.
- Least privilege: tools scoped per user, read-only by default; require human confirmation for sensitive actions.
- Separate privileged planning from untrusted content processing (dual-LLM / quarantined LLM patterns, CaMeL-style capability control).
- Input/output classifiers (Prompt Guard, Lakera, Azure Prompt Shields, Bedrock Guardrails, Llama Guard), allow-listed egress, no auto-rendering of model-generated links/images that could exfiltrate data.

## Guardrails
- Input: PII detection/redaction (Presidio), topic restrictions, jailbreak detection, size limits.
- Output: schema validation, toxicity and safety classifiers, groundedness checks, PII scrubbing, policy checks, citation enforcement.
- Frameworks: NVIDIA NeMo Guardrails, Guardrails AI, Llama Guard, AWS Bedrock Guardrails, Azure AI Content Safety, Google Model Armor.

## Data protection
- Classify data; minimise what is sent to models; redact or tokenise PII/PHI.
- Use enterprise endpoints with no training on customer data, zero data retention where needed, regional processing, private networking (PrivateLink, Private Endpoints, VPC-SC), customer-managed keys.
- Enforce row/document-level access control in retrieval; separate tenants in vector stores.
- Secure secrets (never in prompts), audit logs with retention policies, encryption in transit/at rest.

## Red teaming and safety testing
- Test jailbreaks, injection, data exfiltration, harmful content, bias and fairness, hallucination on critical facts.
- Tools: Garak, PyRIT (Microsoft), promptfoo red-team, Giskard; frameworks: MITRE ATLAS, NIST AI 600-1 (GenAI profile).
- Re-run after model, prompt or tool changes; include in release gates.
