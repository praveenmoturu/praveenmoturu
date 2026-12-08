---
title: Prompt and Context Engineering
tags: [prompting, prompt engineering, context engineering, structured output, few-shot]
audience: [fda, fde]
---

## Core principles
- Be explicit: role, goal, audience, constraints, output format, length and tone.
- Provide context the model cannot know: domain definitions, policies, examples, retrieved documents.
- Separate instructions from data with clear delimiters (XML tags, Markdown headings, triple quotes) — also reduces prompt-injection risk.
- Put long documents first and the question/instructions last for long-context prompts.
- Prefer positive instructions ("respond in JSON matching this schema") over long lists of don'ts.
- Iterate against an eval set, not against a single example.

## Techniques
- **Zero-shot**: instruction only. **Few-shot**: 2–5 diverse, representative input→output examples; examples strongly steer format and style.
- **Chain of thought**: ask the model to reason step by step (or use a reasoning model); hide reasoning from end users if needed.
- **Decomposition / prompt chaining**: split complex tasks into sequential prompts (extract → analyse → draft → critique).
- **Self-consistency**: sample several answers and take the majority. **Reflection/critique**: a second pass checks and fixes the first.
- **Role/persona** prompting to set expertise and tone.
- **Grounding**: "Answer only from the provided context; if the answer is not there, say you don't know" + require citations.
- **Prefill** (Anthropic) or response-format hints to force the start of the output.

## Structured outputs
- Use native JSON mode / structured outputs (JSON Schema) or tool/function calling to guarantee machine-parseable output.
- Validate with Pydantic/Zod; on failure, retry with the validation error in the prompt.
- Libraries: Instructor, Outlines, Guidance, BAML, LangChain output parsers.

## Context engineering
- The craft of deciding what goes into the context window for each LLM call: system prompt, tools, retrieved knowledge, memory, conversation history, examples.
- Keep context relevant and compact: summarise or trim history, retrieve just-in-time, deduplicate, order by importance.
- Use prompt caching (OpenAI automatic, Anthropic cache_control, Gemini context caching) for large stable prefixes — large cost and latency savings.

## Prompt management in production
- Version prompts in source control or a prompt registry (LangSmith, Langfuse, PromptLayer, Humanloop).
- Template with variables; never concatenate untrusted input into instructions without delimiters.
- Run regression evals on every prompt change; track model + prompt version in traces.
- Write system prompts as specs: purpose, inputs, rules, edge cases, output format, examples.
