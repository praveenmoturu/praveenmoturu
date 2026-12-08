---
title: Fine-Tuning, Alignment and Model Customisation
tags: [fine-tuning, lora, qlora, sft, dpo, rlhf, distillation, training, customization]
audience: [fda, fde]
---

## Decision ladder: prompt → RAG → fine-tune → pre-train
1. Prompt engineering and few-shot examples (hours).
2. RAG for knowledge and freshness (days).
3. Fine-tuning for consistent behaviour, format, tone, domain jargon, tool-use patterns, or to make a smaller/cheaper model match a larger one (weeks).
4. Continued pre-training on large domain corpora (rare; months, large budgets).
5. Training from scratch (almost never justified for enterprises).
- Fine-tune when you have a stable task, an eval set showing prompting plateaued, and ideally 500–10,000+ high-quality examples.

## Methods
- **Full fine-tuning**: update all weights — best quality, highest compute and memory.
- **PEFT**: LoRA (low-rank adapters, typically r=8–64), QLoRA (LoRA on a 4-bit quantised base — fine-tune 70B-class on a single large GPU), adapters, prefix tuning. Adapters are small and swappable (multi-LoRA serving).
- **SFT** on prompt→ideal response pairs; **DPO/ORPO/KTO** on preference pairs (chosen vs rejected) — simpler than RLHF; **RLHF/PPO/GRPO** with reward models or verifiable rewards for reasoning.
- **Distillation**: generate outputs from a strong teacher model to train a smaller student (check provider terms of service).
- **Embedding and reranker fine-tuning** on domain query–document pairs often gives large retrieval gains cheaply.

## Tooling
- Hugging Face Transformers, PEFT, TRL, Accelerate, DeepSpeed, FSDP; Axolotl, Unsloth (fast, memory-efficient), LLaMA-Factory, torchtune; MosaicML/Databricks, Together, Fireworks, Predibase, Modal.
- Managed: OpenAI fine-tuning (incl. vision and preference/RFT), Azure OpenAI, Vertex AI tuning, Bedrock custom models, SageMaker JumpStart.

## Data is the work
- Quality > quantity: consistent, correct, diverse examples that mirror production inputs.
- Clean, deduplicate, remove PII, balance classes, hold out a test set (never train on eval data).
- Synthetic data generation with a strong model + human review is common; filter with LLM-as-judge.
- Use the chat template of the base model; mask prompt tokens in the loss.

## Training hygiene
- Hyperparameters: LR (LoRA ~1e-4–2e-4; full FT ~1e-5), epochs 1–3, warmup, batch size via gradient accumulation.
- Watch for overfitting and catastrophic forgetting; compare against the base model on general benchmarks and your eval set.
- Track experiments (Weights & Biases, MLflow); version data, code, config and artefacts.
- After training: merge or serve adapters, quantise (GPTQ, AWQ, GGUF), run safety and regression evals before release.
