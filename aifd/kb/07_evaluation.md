---
title: Evaluation of AI and LLM Systems
tags: [evaluation, evals, metrics, llm-as-judge, testing, benchmarks, quality]
audience: [fda, fde]
---

## Why evals come first
- Evals are the unit tests and acceptance criteria of AI systems. Without them you cannot compare prompts, models or architectures, detect regressions, or prove value to the customer.
- Build the eval set in week one from real (or realistic) user inputs, with domain experts defining "good".

## Types of evaluation
- **Offline**: run a fixed dataset through the system on every change (CI). Golden sets of 50–500 cases, covering common, edge and adversarial cases.
- **Online**: A/B tests, user feedback (thumbs, edits, escalations), implicit signals (copy, retry, abandonment), production sampling with human review.
- **Human evaluation**: expert graders with rubrics; measure inter-annotator agreement.
- **Red teaming**: adversarial testing for safety, security, jailbreaks, bias.

## Metrics
- Classification/extraction: accuracy, precision, recall, F1, exact match, field-level accuracy.
- Generation: correctness vs reference, faithfulness/groundedness, relevance, completeness, conciseness, tone, format validity; BLEU/ROUGE/BERTScore are weak proxies for LLM output.
- RAG: recall@k, MRR, nDCG, context precision, faithfulness, citation accuracy.
- Agents: task success rate, tool-call accuracy, trajectory efficiency (steps, tokens), cost per task, safety violations.
- Operational: latency (p50/p95 TTFT and total), throughput, error rate, cost per request.
- Business: deflection rate, handle time, conversion, CSAT, hours saved — tie these to the business case.

## LLM-as-judge
- Use a strong model with a precise rubric to grade outputs (pointwise scores, pairwise preference, or reference-based checks).
- Calibrate against human labels (aim for high agreement), use binary or small-scale scores, ask for reasoning before the score, randomise order in pairwise comparisons, and watch for verbosity and self-preference bias.
- Prefer deterministic checks (regex, JSON schema, code execution, SQL result match) whenever possible.

## Tools
- promptfoo, DeepEval, RAGAS, OpenAI Evals, Inspect (UK AISI), LangSmith, Langfuse, Braintrust, Arize Phoenix, Weights & Biases Weave, MLflow LLM evaluate, TruLens, Giskard, Patronus, Galileo.

## Eval-driven development loop
1. Collect inputs → 2. define success criteria and rubric → 3. baseline → 4. change one thing (prompt/model/retrieval) → 5. re-run evals → 6. inspect failures (error analysis by category) → 7. repeat. Gate deployments on eval thresholds.
