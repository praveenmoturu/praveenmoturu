---
title: AI and Machine Learning Foundations
tags: [foundations, machine learning, deep learning, transformers, neural networks]
audience: [fda, fde]
---

## What AI, ML and deep learning are
- **Artificial intelligence**: systems performing tasks that normally need human intelligence (perception, language, reasoning, planning).
- **Machine learning (ML)**: algorithms that learn patterns from data instead of hand-written rules. Paradigms: supervised (labelled data), unsupervised (structure discovery), self-supervised (labels derived from the data itself, e.g. next-token prediction), and reinforcement learning (learning from rewards).
- **Deep learning**: ML with multi-layer neural networks trained by gradient descent and backpropagation. Dominant for unstructured data (text, images, audio, video).
- **Generative AI**: models that produce new content (text, code, images, audio, video) — LLMs, diffusion models, multimodal models.

## Neural network essentials
- Layers of weighted sums followed by non-linear activations (ReLU, GELU, SwiGLU).
- Training minimises a loss (cross-entropy for classification/language modelling, MSE for regression) with optimisers such as SGD, Adam, AdamW.
- Key concepts: learning rate and schedules (warmup, cosine decay), batch size, epochs, regularisation (dropout, weight decay), normalisation (LayerNorm, RMSNorm), overfitting vs underfitting, bias–variance trade-off.
- Architectures: MLPs, CNNs (vision), RNN/LSTM (legacy sequence models), Transformers (current default for language and increasingly vision/audio), diffusion models (image/video generation), state-space models (Mamba) and hybrids for long sequences.

## The Transformer
- Introduced in "Attention Is All You Need" (2017). Core block: multi-head self-attention + feed-forward network, with residual connections and normalisation.
- **Self-attention** lets every token weigh every other token: softmax(QKᵀ/√d)·V. Cost grows quadratically with sequence length, which drives context-window limits and optimisations (FlashAttention, sliding-window, grouped-query attention, KV caching).
- Variants: encoder-only (BERT — classification, embeddings), decoder-only (GPT, Llama, Claude — generation), encoder–decoder (T5 — translation, summarisation).
- Positional information via learned embeddings, sinusoidal encodings, RoPE or ALiBi; RoPE scaling extends context length.
- **Mixture of Experts (MoE)**: routes each token to a subset of expert FFNs, increasing parameter count without proportional compute (e.g. Mixtral, DeepSeek-V3, many frontier models).

## Tokens, embeddings and context
- Text is split into **tokens** (sub-words via BPE/SentencePiece). Roughly 1 token ≈ 4 English characters ≈ 0.75 words; code and non-English languages often use more tokens.
- **Embeddings** map tokens or whole texts to dense vectors where semantic similarity ≈ vector proximity (cosine similarity). Basis of semantic search and RAG.
- **Context window**: maximum tokens (prompt + output) the model can attend to. Long context is not free: cost, latency and "lost in the middle" accuracy degradation grow with length.

## How LLMs are built
1. **Pre-training**: self-supervised next-token prediction on trillions of tokens of web, code, books and curated data. Produces a base model.
2. **Supervised fine-tuning (SFT) / instruction tuning**: train on prompt–response demonstrations.
3. **Preference alignment**: RLHF (reward model + PPO), DPO, RLAIF/Constitutional AI to make outputs helpful, honest and harmless.
4. **Reasoning training**: reinforcement learning on verifiable tasks (maths, code) producing "reasoning" or "thinking" models that spend extra test-time compute (chain of thought) before answering.
- **Scaling laws** (Kaplan 2020, Chinchilla 2022): loss falls predictably with more parameters, data and compute; Chinchilla-optimal ≈ 20 tokens per parameter, though modern models are over-trained for cheaper inference.

## Inference and decoding
- Generation is autoregressive: predict a distribution over the next token, sample, append, repeat.
- Decoding controls: temperature (randomness), top-p/nucleus, top-k, max tokens, stop sequences, frequency/presence penalties, seed for reproducibility.
- Low temperature (0–0.3) for extraction, classification, code; higher (0.7–1.0) for brainstorming and creative writing.
- **Hallucination**: fluent but false output, caused by the model predicting plausible text rather than retrieving facts. Mitigate with grounding (RAG), citations, constrained outputs, verification steps and evals.

## Key terminology cheat sheet
- Parameters/weights, inference, latency (time to first token, TTFT; tokens per second), throughput.
- Zero-shot, few-shot, in-context learning, chain-of-thought.
- Open-weight vs closed/proprietary models; base vs instruct vs reasoning models.
- Multimodal: models that accept/produce text, images, audio, video.
- Agent: an LLM in a loop that plans and calls tools to achieve a goal.
