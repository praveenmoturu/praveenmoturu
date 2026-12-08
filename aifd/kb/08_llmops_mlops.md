---
title: LLMOps, MLOps and Production Deployment
tags: [llmops, mlops, deployment, serving, observability, ci/cd, monitoring, docker, kubernetes]
audience: [fda, fde]
---

## Production architecture for LLM apps
- Client → API gateway (auth, rate limits) → application/orchestration service → LLM gateway (routing, fallbacks, caching, cost tracking, PII redaction) → model providers or self-hosted models; plus retrieval services, tool APIs, state store, and an observability pipeline.
- LLM gateways: LiteLLM, Portkey, Kong AI Gateway, Cloudflare AI Gateway, Azure API Management, AWS Bedrock cross-region inference.

## Serving self-hosted models
- Inference engines: **vLLM** (PagedAttention, continuous batching — common default), Hugging Face TGI, NVIDIA TensorRT-LLM + Triton / NIM, SGLang, llama.cpp / Ollama (local, CPU/Apple silicon), LM Studio.
- Platforms: KServe, Ray Serve/Anyscale, BentoML, SageMaker endpoints, Vertex AI endpoints, Azure ML, Modal, Baseten, Replicate, Together, Fireworks.
- Optimise: quantisation (FP8, INT8, INT4 AWQ/GPTQ), continuous batching, KV-cache reuse/prefix caching, speculative decoding, tensor/pipeline parallelism, autoscaling on queue depth.

## Reliability patterns
- Timeouts, retries with exponential backoff and jitter, circuit breakers, provider/model fallbacks, request hedging for latency.
- Streaming responses for UX; idempotency keys for tool actions.
- Semantic and exact-match caching; prompt caching for repeated prefixes.
- Rate-limit and token-budget management per tenant/user.

## Observability
- Trace each request: prompt/version, model, parameters, retrieved docs, tool calls, outputs, tokens, cost, latency, user feedback.
- Tools: Langfuse, LangSmith, Arize Phoenix, Helicone, Datadog LLM Observability, New Relic, Honeycomb, OpenTelemetry GenAI semantic conventions, OpenLLMetry.
- Dashboards and alerts: error rates, p95 latency, cost/day, eval scores on sampled traffic, guardrail trigger rates, drift in input topics.

## CI/CD for AI
- Version code, prompts, configs, datasets, models and indexes together.
- Pipeline: lint/type-check → unit tests → offline evals with thresholds → security scans → build container → deploy to staging → smoke + eval on staging → canary/blue-green → production.
- Infrastructure as code (Terraform, Pulumi, Bicep, CDK); containers (Docker) on Kubernetes, serverless (Cloud Run, Lambda, Azure Container Apps) or managed platforms.

## Classical MLOps
- Lifecycle: data ingestion → feature engineering → training → validation → registry → deployment → monitoring → retraining.
- Tools: MLflow (tracking, registry), Kubeflow, SageMaker Pipelines, Vertex AI Pipelines, Azure ML, Databricks, Metaflow, ZenML, DVC, Feast/Tecton (feature stores), Great Expectations/Soda (data quality), Evidently/WhyLabs (drift).
- Monitor data drift, concept drift, prediction distributions and business KPIs; schedule or trigger retraining.
