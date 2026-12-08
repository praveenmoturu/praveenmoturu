---
title: LLM and Model Landscape and Selection
tags: [models, vendors, llm selection, openai, anthropic, google, meta, mistral, open-weight]
audience: [fda, fde]
---

## Major model families (verify current versions and pricing)
- **OpenAI**: GPT-4o / GPT-4.1 family (general multimodal), o-series and GPT-5-class reasoning models, embeddings (text-embedding-3-small/large), Whisper and TTS, image generation. Available via OpenAI API and Azure OpenAI.
- **Anthropic**: Claude family (Haiku = fast/cheap, Sonnet = balanced workhorse, Opus = most capable). Strong at coding, long documents, agentic tool use and instruction following. Available via Anthropic API, AWS Bedrock and Google Vertex AI.
- **Google**: Gemini (Flash = fast/cheap, Pro = most capable), very long context and native multimodality (video/audio); Gemma open-weight models. Via Gemini API and Vertex AI.
- **Meta**: Llama open-weight family (8B to 400B+ class), widely fine-tuned and self-hosted.
- **Mistral**: Mistral/Mixtral open-weight and commercial models, strong European data-residency story.
- **Others**: DeepSeek (open-weight reasoning/MoE), Qwen (Alibaba, strong open-weight multilingual/coding), Cohere (Command, Embed, Rerank — enterprise RAG), xAI Grok, Microsoft Phi (small models), IBM Granite, NVIDIA Nemotron.
- Embedding/rerank specialists: OpenAI, Cohere, Voyage AI, Jina, BGE/E5/GTE/Nomic open models.

## Closed API vs open-weight self-hosting
| Factor | Closed API (OpenAI, Anthropic, Gemini) | Open-weight (Llama, Mistral, Qwen, DeepSeek) |
|---|---|---|
| Quality ceiling | Highest frontier capability | Close behind; excellent for narrow tasks |
| Time to value | Minutes | Days–weeks (infra, serving, ops) |
| Data control | Vendor terms, regional endpoints, zero-retention options | Full control, air-gapped possible |
| Cost profile | Pay per token, no idle cost | GPU fixed cost; cheaper at high steady volume |
| Customisation | Prompting, limited fine-tuning | Full fine-tuning, quantisation, distillation |
| Ops burden | Low | High (scaling, patching, monitoring) |

## Model selection framework
1. **Define the task** and quality bar with an eval set — never select on leaderboards alone.
2. **Shortlist** 3–4 models across tiers (frontier, mid, small/open).
3. **Measure** quality, latency (TTFT, tokens/s), cost per task, context needs, tool-use reliability, structured-output support, multilingual ability.
4. **Check constraints**: data residency, compliance certifications (SOC 2, HIPAA BAA, ISO 27001), cloud alignment, rate limits, SLAs, model deprecation policy.
5. **Route**: use a cheap model for easy/high-volume steps and a frontier/reasoning model only where needed (model cascades, LLM routers).
6. **Abstract** the provider behind an interface or gateway (LiteLLM, Portkey, cloud gateways) to avoid lock-in and enable fallbacks.

## When to use reasoning models
- Multi-step maths, complex code generation and debugging, planning, analysis over many constraints, agentic tasks with long horizons.
- Trade-offs: higher latency and cost (thinking tokens are billed); often unnecessary for extraction, classification, summarisation or simple chat.
- Control via reasoning-effort/thinking-budget parameters.

## Small language models (SLMs)
- 1–14B parameter models (Phi, Gemma, Llama 8B, Qwen 7B, Mistral 7B) run on a single GPU, laptop or edge device.
- Great for classification, extraction, routing, PII detection and fine-tuned narrow tasks at very low cost/latency.

## Benchmarks and their limits
- Common: MMLU/MMLU-Pro (knowledge), GPQA (expert science), SWE-bench (real coding), HumanEval/LiveCodeBench (code), MATH/AIME (maths), ARC-AGI, LMArena (human preference), MTEB (embeddings), RULER/needle-in-a-haystack (long context), τ-bench/BFCL (tool use).
- Leaderboards suffer contamination and may not reflect your domain — always run task-specific evals.
