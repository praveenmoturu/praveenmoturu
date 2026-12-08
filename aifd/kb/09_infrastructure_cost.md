---
title: AI Infrastructure, Performance and Cost
tags: [infrastructure, gpu, cost, latency, quantization, tco, performance, finops]
audience: [fda, fde]
---

## Compute
- GPUs: NVIDIA H100/H200/B200 (frontier training/serving), A100, L40S, L4/A10G (cost-effective inference), AMD MI300X; Google TPUs; AWS Trainium/Inferentia; Apple silicon and CPUs for small local models.
- Memory rule of thumb for inference: parameters × bytes per parameter (FP16 = 2 bytes, INT8 = 1, INT4 = 0.5) + KV cache + overhead. A 70B model needs ~140 GB in FP16 (2× 80 GB GPUs) or ~40 GB in 4-bit.
- KV cache grows with batch size × context length; long-context serving is memory-bound.

## Latency levers
- Smaller/faster model or model cascade; quantisation; speculative decoding.
- Fewer tokens: shorter prompts, prompt caching, concise outputs, structured outputs.
- Streaming to reduce perceived latency; parallelise independent LLM calls.
- Co-locate retrieval and inference; choose regions close to users; provisioned throughput for predictable latency.

## Cost modelling
- API cost per request = input tokens × input price + output tokens × output price (+ cached-token discounts, reasoning tokens). Output tokens are typically 3–5× pricier than input.
- Monthly cost = requests/day × 30 × cost per request; model peak vs average load.
- Self-hosting cost = GPU hours (incl. idle and redundancy) + engineering/ops + networking/storage. Break-even vs API typically requires high, steady utilisation.
- Include hidden costs: embeddings and re-indexing, vector DB, evals (LLM-as-judge calls), observability, human review, egress.

## Cost optimisation playbook
1. Measure cost per task and per user/tenant.
2. Route easy requests to small models; reserve frontier/reasoning models for hard cases.
3. Cache (prompt caching, semantic cache, response cache).
4. Trim context (better retrieval, summarised history), cap output length.
5. Use batch APIs (typically ~50% cheaper) for offline workloads.
6. Fine-tune/distil a small model for high-volume narrow tasks.
7. Negotiate committed-use/provisioned throughput at scale.

## Sizing example
- 10,000 requests/day × (2,000 input + 400 output tokens): about 20M input and 4M output tokens/day. Multiply by the current per-million-token price of each candidate model to compare monthly cost, then add retrieval, hosting and observability overhead.
